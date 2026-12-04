"""Bounded linear structure–function benchmark. Synthetic demo is software evidence only.

Use --demo, or --config with a permitted CSV dataset, pinned provenance, weights and
disjoint session splits. No model downloads, remote code or paid compute are used.
"""
import argparse
import csv
import hashlib
import json
import math
import random
from pathlib import Path
from urllib.parse import urlparse


def solve(matrix, rhs):
    n = len(rhs)
    rows = [list(matrix[i]) + [rhs[i]] for i in range(n)]
    for col in range(n):
        pivot = max(range(col, n), key=lambda i: abs(rows[i][col]))
        if abs(rows[pivot][col]) < 1e-12:
            raise ValueError('Singular fit; more independent data or a different prespecified model is needed')
        rows[col], rows[pivot] = rows[pivot], rows[col]
        scale = rows[col][col]
        rows[col] = [v / scale for v in rows[col]]
        for i in range(n):
            if i != col:
                scale = rows[i][col]
                rows[i] = [a - scale * b for a, b in zip(rows[i], rows[col])]
    return [row[-1] for row in rows]


def fit(x, y):
    size = len(x[0])
    matrix = [[sum(row[i] * row[j] for row in x) for j in range(size)] for i in range(size)]
    for i in range(size):
        matrix[i][i] += 1e-8
    rhs = [sum(row[i] * value for row, value in zip(x, y)) for i in range(size)]
    return solve(matrix, rhs)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def evaluate(rows, weights, train_sessions, test_sessions, seed=41):
    if not set(train_sessions) or not set(test_sessions) or set(train_sessions) & set(test_sessions):
        raise ValueError('Nonempty disjoint training and test sessions are required')
    if len(rows) > 100000:
        raise ValueError('Pilot is limited to 100,000 observations')
    n = len(weights)
    if n < 2 or n > 20 or any(len(row) != n for row in weights):
        raise ValueError('Weights must be square with 2–20 nodes for this bounded pilot')
    if not all(isinstance(v, (int, float)) and math.isfinite(v) for row in weights for v in row):
        raise ValueError('Non-finite weight')
    by_session = {}
    for row in rows:
        if not math.isfinite(row['time']) or len(row['x']) != n or len(row['u']) != n or not all(math.isfinite(v) for v in row['x'] + row['u']):
            raise ValueError('Wrong dimensionality or non-finite measurement')
        by_session.setdefault(row['session'], []).append(row)
    if not (set(train_sessions) | set(test_sessions)).issubset(by_session):
        raise ValueError('A declared session is missing')
    interval = None
    for group in by_session.values():
        group.sort(key=lambda r: r['time'])
        if len(group) < 3 or len({r['time'] for r in group}) != len(group):
            raise ValueError('Sessions need at least three distinct, ordered time points')
        steps = [b['time'] - a['time'] for a, b in zip(group[:-1], group[1:])]
        if interval is None:
            interval = steps[0]
        if any(not math.isclose(step, interval, rel_tol=1e-6, abs_tol=1e-9) for step in steps):
            raise ValueError('This pilot requires the same regular sampling interval within and across sessions')
    def pairs(names):
        return [(a, b) for name in names for a, b in zip(by_session[name][:-1], by_session[name][1:])]
    train, test = pairs(train_sessions), pairs(test_sessions)
    if len(train) < max(10, 3 * n) or len(test) < 5:
        raise ValueError('Too few transitions for this pilot')
    perm = list(range(n))
    random.Random(seed).shuffle(perm)
    if perm == list(range(n)):
        perm = perm[1:] + perm[:1]
    wrong = [[weights[perm[i]][perm[j]] for j in range(n)] for i in range(n)]
    variants = ['autoregressive_baseline', 'connectome_constrained', 'permuted_connectome', 'unconstrained_linear']
    metrics = {}
    for variant in variants:
        errors = []
        for node in range(n):
            def features(state):
                if variant == 'autoregressive_baseline':
                    return [1.0, state[node]]
                if variant == 'unconstrained_linear':
                    return [1.0] + state
                w = weights if variant == 'connectome_constrained' else wrong
                return [1.0, state[node], dot(w[node], state)]
            # The supplied u is a known additive drive at t, shared by all models.
            coeff = fit([features(a['x']) for a, _ in train], [b['x'][node] - a['u'][node] for a, b in train])
            errors += [(dot(coeff, features(a['x'])) + a['u'][node] - b['x'][node]) ** 2 for a, b in test]
        metrics[variant] = {'one_step_mse': sum(errors) / len(errors), 'predicted_values': len(errors)}
    return {'metrics': metrics, 'train_transitions': len(train), 'test_transitions': len(test), 'nodes': n, 'permutation_seed': seed, 'node_permutation': perm}


def demo():
    rng = random.Random(20261204)
    weights = [[0, 0.30, -0.20, 0], [0.20, 0, 0, 0.25], [0, -0.25, 0, 0.20], [0.25, 0, 0.20, 0]]
    rows = []
    for session in range(8):
        state = [rng.uniform(-0.2, 0.2) for _ in weights]
        for time in range(100):
            drive = [rng.uniform(-0.15, 0.15) for _ in weights]
            rows.append({'session': f's{session}', 'time': time, 'x': state[:], 'u': drive})
            state = [0.45 * state[i] + (0.7 + i * 0.05) * dot(w, state) + drive[i] + rng.gauss(0, 0.005) for i, w in enumerate(weights)]
    return rows, weights


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--demo', action='store_true')
    source.add_argument('--config', type=Path)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    if args.demo:
        rows, weights = demo()
        config = {'species': 'synthetic', 'dataset_version': 'synthetic-linear-v1', 'train_sessions': ['s0', 's1', 's2', 's3'], 'test_sessions': ['s4', 's5', 's6', 's7'], 'source_url': None}
        checksum = hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest()
    else:
        config = json.loads(args.config.read_text(encoding='utf-8'))
        for key in ['csv_path', 'weights', 'species', 'dataset_version', 'source_url', 'access_terms', 'train_sessions', 'test_sessions', 'split_rationale', 'sampling_interval', 'drive_definition']:
            if not config.get(key) or (isinstance(config[key], str) and 'REPLACE' in config[key]):
                raise ValueError(f'Configuration missing {key}')
        source_url = urlparse(config['source_url'])
        if source_url.scheme != 'https' or not source_url.hostname or source_url.username or source_url.password:
            raise ValueError('Pinned source provenance needs an HTTPS URL without embedded credentials')
        if config['species'] not in ['human', 'mouse', 'fly', 'other', 'synthetic']:
            raise ValueError('Declare a valid species')
        path = (args.config.parent / config['csv_path']).resolve()
        if path.stat().st_size > 10 * 1024 * 1024:
            raise ValueError('Pilot CSV limit: 10 MiB. Use a bounded permitted derivative.')
        weights = config['weights']
        rows = []
        with path.open(encoding='utf-8', newline='') as stream:
            for row in csv.DictReader(stream):
                rows.append({'session': row['session'], 'time': float(row['time']), 'x': [float(row[f'x{i}']) for i in range(len(weights))], 'u': [float(row[f'u{i}']) for i in range(len(weights))]})
        checksum = hashlib.sha256(path.read_bytes()).hexdigest()
    result = {'schema_version': 1, 'result_kind': 'synthetic_software_demonstration' if args.demo else 'submitted_data_analysis', 'review_status': 'submitted', 'endpoint_id': 'MTS-ENDPOINT-001', 'species': config['species'], 'dataset_version': config['dataset_version'], 'source_url': config.get('source_url'), 'input_sha256': checksum, 'split': {k: config[k] for k in ['train_sessions', 'test_sessions']}, **evaluate(rows, weights, config['train_sessions'], config['test_sessions']), 'scope': 'One-step linear prediction with known additive drive; no causal inference, clinical efficacy, retained cognitive gain or region unlock.', 'limitations': 'Session separation does not establish independent specimens. Sampling regularity, measurement meaning, noise, data leakage and model suitability need expert review. Synthetic fit is expected from the generator and provides no biological evidence.'}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    print(json.dumps({'result_kind': result['result_kind'], 'species': result['species'], 'metrics': result['metrics']}, indent=2))


if __name__ == '__main__':
    main()
