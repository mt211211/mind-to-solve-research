"""Offline packet completeness/checksum check. Does not establish scientific validity."""
import argparse
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import urlparse


def validate(packet, root):
    errors = []
    def require(test, message):
        if not test:
            errors.append(message)
    def text(value):
        return isinstance(value, str) and bool(value.strip()) and not value.startswith('REPLACE')
    def https(value):
        try:
            p = urlparse(value)
            return p.scheme == 'https' and bool(p.hostname) and not p.username and not p.password
        except (ValueError, TypeError):
            return False
    require(isinstance(packet, dict), 'packet must be an object')
    if not isinstance(packet, dict):
        return errors
    require(packet.get('schema_version') == 1, 'schema_version must be 1')
    for key in ['packet_id', 'claim', 'population_and_specimen_scope', 'method', 'environment', 'reproduction_steps', 'limitations', 'data_release_check', 'resource_use']:
        require(text(packet.get(key)), f'{key} must be completed')
    require(bool(re.fullmatch(r'MTS-\d{3}', str(packet.get('target_id', '')))), 'target_id must be MTS-###')
    require(packet.get('outcome') in ['metadata_only', 'positive', 'null', 'inconclusive', 'reproduction_failed'], 'outcome must be explicit')
    require(packet.get('review_status') == 'submitted', 'submission review_status must be submitted; acceptance is a separate maintainer decision')
    authors = packet.get('authors')
    require(isinstance(authors, list) and bool(authors) and all(text(x) for x in authors), 'authors must be a nonempty list')
    lineage = packet.get('model_and_data_lineage')
    require(isinstance(lineage, list) and bool(lineage) and all(text(x) for x in lineage), 'model_and_data_lineage must be recorded (including no model used, when appropriate)')
    sources = packet.get('sources')
    require(isinstance(sources, list) and bool(sources), 'sources must be a nonempty list')
    for n, source in enumerate(sources if isinstance(sources, list) else []):
        if not isinstance(source, dict):
            errors.append(f'source {n} must be an object')
            continue
        for key in ['title', 'version_or_access_date', 'access_and_license_scope', 'species', 'modality', 'spatial_scope']:
            require(text(source.get(key)), f'source {n}: {key} missing')
        require(https(source.get('url')), f'source {n}: HTTPS URL required')
    outputs = packet.get('outputs')
    require(isinstance(outputs, list) and bool(outputs), 'outputs must include a local permitted artifact and SHA-256')
    for n, output in enumerate(outputs if isinstance(outputs, list) else []):
        if not isinstance(output, dict):
            errors.append(f'output {n} must be an object')
            continue
        relative = output.get('path')
        if not text(relative) or Path(relative).is_absolute():
            errors.append(f'output {n}: relative path required')
            continue
        target = (root / relative).resolve()
        if not target.is_relative_to(root.resolve()):
            errors.append(f'output {n}: path outside repository')
            continue
        require(bool(re.fullmatch('[a-f0-9]{64}', str(output.get('sha256', '')))), f'output {n}: valid SHA-256 required')
        if not target.is_file():
            errors.append(f'output {n}: file missing')
        elif target.stat().st_size > 10 * 1024 * 1024:
            errors.append(f'output {n}: exceeds this pilot validator 10 MiB file limit; use a small manifest pointing to the archive')
        else:
            require(hashlib.sha256(target.read_bytes()).hexdigest() == output.get('sha256'), f'output {n}: checksum mismatch')
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('packets', nargs='*', type=Path)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    paths = args.packets or sorted((args.root / 'evidence-packets').glob('*.json'))
    if not paths:
        parser.error('no packets found')
    failed = False
    for path in paths:
        try:
            errors = validate(json.loads(path.read_text(encoding='utf-8')), args.root)
        except (OSError, ValueError) as exc:
            errors = [str(exc)]
        if errors:
            failed = True
            print(f'FAIL {path}: ' + '; '.join(errors))
        else:
            print(f'PASS {path}: completeness and artifact hash only; scientific review pending')
    raise SystemExit(1 if failed else 0)


if __name__ == '__main__':
    main()
