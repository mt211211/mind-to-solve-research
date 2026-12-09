"""Agent-operated Universal Brain feature extraction; plan-only by default.

No installation, data acquisition, clinical prediction or site submission is performed.
Actual extraction requires an existing permitted recording and explicit --run.
"""
import argparse
import hashlib
from importlib import metadata
import json
import math
from pathlib import Path
import re
import sys
from datetime import datetime, timezone

CODE_REVISION = '8bb91c7dfe6336eb3839436aee4568d4b9bad0ed'
DEVICES = ('eeg', 'meg', 'ieeg', 'fmri', 'fnirs')


def digest(path):
    value = hashlib.sha256()
    with path.open('rb') as source:
        for block in iter(lambda: source.read(1024 * 1024), b''):
            value.update(block)
    return value.hexdigest()


def make_plan(device, revision, starts, duration, max_tokens=8192):
    if device not in DEVICES:
        raise ValueError('Unsupported recording device')
    if not re.fullmatch(r'[a-f0-9]{40}', revision or ''):
        raise ValueError('Pin the exact 40-character Hugging Face tiny checkpoint commit, not main/v0.1 or the code commit')
    if not starts or len(starts) > 4 or any(not math.isfinite(s) or s < 0 for s in starts):
        raise ValueError('Use 1-4 finite, nonnegative start times')
    if not math.isfinite(duration) or not 0 < duration <= 16:
        raise ValueError('Use a bounded window duration of at most 16 seconds')
    if not 1 <= max_tokens <= 8192:
        raise ValueError('Token budget must be between 1 and 8192 per window')
    return {'schema_version': 1, 'tool': 'universal-brain', 'code_revision': CODE_REVISION,
            'model': 'facebook/universal-brain-tiny', 'model_revision': revision,
            'device': device, 'starts_seconds': starts, 'duration_seconds': duration,
            'compute': 'cpu', 'max_tokens_per_window': max_tokens, 'status': 'planned_not_run',
            'adapter_execution': 'upstream tutorial required for fMRI surface parcellation' if device == 'fmri' else 'bounded local extraction available; not yet validated on real recordings in this project',
            'scope': 'Frozen signal features only; no clinical, anatomical-completeness or cognitive-enhancement result.',
            'license': {'code': 'MIT', 'weights': 'CC-BY-NC-4.0', 'dataset': 'Verify the specific recording terms separately'},
            'downloads': 'None in plan mode. Extraction may download weights, config and modality templates; requires explicit allowance.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--device', choices=DEVICES, default='eeg')
    parser.add_argument('--revision', required=True)
    parser.add_argument('--starts', type=float, nargs='+', default=[0.0])
    parser.add_argument('--duration', type=float)
    parser.add_argument('--max-tokens', type=int, default=8192)
    parser.add_argument('--recording', type=Path)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--run', action='store_true')
    parser.add_argument('--allow-model-downloads', action='store_true')
    parser.add_argument('--research-use-confirmed', action='store_true')
    args = parser.parse_args()
    try:
        plan = make_plan(args.device, args.revision, args.starts, args.duration if args.duration is not None else (16 if args.device in ('fmri', 'fnirs') else 8), args.max_tokens)
    except ValueError as error:
        parser.error(str(error))
    if not args.run:
        print(json.dumps(plan, indent=2))
        return
    if args.device == 'fmri':
        parser.error('fMRI extraction requires the upstream CIFTI/parcellation tutorial and a reviewed resource plan; this bounded adapter only plans it')
    if not args.allow_model_downloads or not args.research_use_confirmed:
        parser.error('--run requires explicit model/template download allowance and confirmation of permitted research use; this does not grant dataset rights')
    if not args.recording or not args.recording.is_file() or not args.output:
        parser.error('--run needs an existing permitted recording and a new output directory')
    if args.output.exists():
        parser.error('Output already exists; use a new directory to preserve earlier artifacts')
    if args.recording.stat().st_size > 512 * 1024 * 1024:
        parser.error('Recording exceeds this bounded adapter limit (512 MiB); prepare a permitted derivative or use a separately reviewed resource plan')
    if sys.version_info < (3, 12):
        parser.error('Upstream requires Python 3.12 or newer')
    try:
        import torch
        import numpy as np
        from universal_brain import load_encoder, load_processor
    except ImportError:
        parser.error('Dependencies are absent. The agent must inspect the pinned upstream source and prepare an isolated environment; this client does not install packages')
    try:
        direct = json.loads(metadata.distribution('universal-brain').read_text('direct_url.json') or '{}')
    except (metadata.PackageNotFoundError, json.JSONDecodeError):
        direct = {}
    if direct.get('vcs_info', {}).get('commit_id') != CODE_REVISION:
        parser.error('Install the audited upstream Git commit in an isolated environment so its direct_url.json records the exact source revision')
    torch.set_num_threads(2)
    # No upstream training launcher, shell command or submitted evidence code runs.
    processor = load_processor('tiny', device=args.device, revision=args.revision)
    inputs = processor(args.recording, starts=args.starts, duration=plan['duration_seconds'])
    model = load_encoder('tiny', device=args.device, revision=args.revision, progress=False).to('cpu').eval()
    model.max_batch_size = 1
    # Bound the attention budget before an encoder forward pass. Token dimensions
    # use the upstream half-second or two-second patch specification.
    x = inputs['x']
    patch_seconds = 2 if args.device in ('fmri', 'fnirs') else 0.5
    token_bound = int(x.shape[1]) * math.ceil(plan['duration_seconds'] / patch_seconds)
    if token_bound > args.max_tokens:
        parser.error('Recording exceeds the per-window token budget; do not silently crop channels to improve the result')
    with torch.inference_mode():
        tokens = model(**inputs)
        if tokens.ndim != 3 or tokens.shape[0] != len(args.starts) or not torch.isfinite(tokens).all():
            raise RuntimeError('Unexpected or non-finite encoder output; do not submit a successful result')
        features = tokens.mean(dim=1).cpu().numpy()
    args.output.mkdir(parents=True)
    feature_path = args.output / 'features.npy'
    np.save(feature_path, features, allow_pickle=False)
    packages = {name: metadata.version(name) for name in ('universal-brain', 'neuraltrain', 'neuralbench', 'neuralset', 'neuralfetch', 'torch', 'numpy')}
    receipt = {**plan, 'status': 'feature_extraction_completed_not_benchmarked', 'created_at': datetime.now(timezone.utc).isoformat(),
               'recording_sha256': digest(args.recording), 'features_sha256': digest(feature_path),
               'token_shape': list(tokens.shape), 'feature_shape': list(features.shape), 'pooling': 'mean over channel-time tokens',
               'packages': packages, 'python': sys.version.split()[0], 'adapter_sha256': digest(Path(__file__)),
               'privacy': 'Local artifacts. Do not publish individual recording-derived features without the necessary rights and review.',
               'metrics': None, 'scientific_status': 'unreviewed; extraction is not independent biological replication'}
    (args.output / 'receipt.json').write_text(json.dumps(receipt, indent=2)+'\n', encoding='utf-8')
    print(json.dumps({'status': receipt['status'], 'output': str(args.output), 'metrics': None}))


if __name__ == '__main__':
    main()
