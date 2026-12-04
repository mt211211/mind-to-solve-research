"""Validate draft research records offline. No acceptance, link fetching or study authorization."""
import argparse
import json
import math
import re
from pathlib import Path
from urllib.parse import urlparse


def public_url(value):
    try:
        p = urlparse(value)
        return p.scheme == 'https' and bool(p.hostname) and not p.username and not p.password
    except (ValueError, TypeError):
        return False


def validate(record, spec, region_ids=None):
    errors = []
    if not isinstance(record, dict):
        return ['record must be an object']
    tool = next((t for t in spec['types'] if t['id'] == record.get('type')), None)
    if tool is None:
        return ['unknown record type']
    if record.get('schema_version') != 1 or record.get('review_status') != 'submitted':
        errors.append('schema_version must be 1 and review_status must be submitted')
    if record.get('endpoint_id') != spec['endpoint_id']:
        errors.append('endpoint_id does not match the endpoint charter')
    for f in tool['fields']:
        name, kind = f['name'], f['type']
        value = record.get(name)
        empty = value is None or value == '' or value == []
        if empty:
            if f['required']:
                errors.append(f'{name}: required')
            continue
        if kind == 'number':
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < f.get('min', 0):
                errors.append(f'{name}: finite nonnegative number required')
        elif kind == 'urls':
            if not isinstance(value, list) or not value or not all(public_url(v) for v in value):
                errors.append(f'{name}: nonempty HTTPS URL list required')
        elif not isinstance(value, str) or not value.strip() or value.startswith('REPLACE'):
            errors.append(f'{name}: completed text required')
        elif kind == 'url' and not public_url(value):
            errors.append(f'{name}: HTTPS URL required')
        elif kind == 'sha256' and not re.fullmatch(r'[a-f0-9]{64}', value):
            errors.append(f'{name}: lowercase SHA-256 required')
        elif kind == 'select' and value not in f['options']:
            errors.append(f'{name}: invalid option')
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9-]{2,79}', str(record.get('record_id', ''))):
        errors.append('record_id: 3–80 letters, digits or hyphens')
    if tool['id'] == 'mapping':
        if region_ids is not None and record.get('region_id') not in region_ids:
            errors.append('region_id: unknown hemisphere/region')
        a, b = record.get('observed_count'), record.get('denominator')
        if isinstance(a, (int, float)) and isinstance(b, (int, float)) and b < a:
            errors.append('denominator cannot be smaller than observed_count')
    if tool['id'] == 'dossier' and record.get('partner_status') == 'documented_commitment' and not public_url(record.get('partner_evidence_url')):
        errors.append('documented partner commitment requires evidence')
    if tool['id'] == 'review' and str(record.get('author', '')).strip().lower() == str(record.get('subject_author', '')).strip().lower():
        errors.append('an author cannot submit their own independent review')
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('files', nargs='*', type=Path)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    static = args.root / 'dist' if (args.root / 'dist' / 'data').is_dir() else args.root
    spec = json.loads((static / 'data' / 'research-tools.json').read_text(encoding='utf-8'))
    regions = json.loads((static / 'data' / 'regions.json').read_text(encoding='utf-8'))
    region_ids = {r['id'] for r in regions['regions']}
    files = args.files or sorted((args.root / 'records').glob('*.json'))
    failed = False
    ids = set()
    for path in files:
        try:
            record = json.loads(path.read_text(encoding='utf-8'))
            errors = validate(record, spec, region_ids)
            if record.get('record_id') in ids:
                errors.append('duplicate record_id')
            ids.add(record.get('record_id'))
        except (OSError, ValueError) as exc:
            errors = [str(exc)]
        if errors:
            failed = True
            print(f'FAIL {path}: ' + '; '.join(errors))
        else:
            print(f'PASS {path}: draft completeness only; scientific review pending')
    if not files:
        print('No submitted research records. Empty registry is valid; no scientific result implied.')
    raise SystemExit(1 if failed else 0)


if __name__ == '__main__':
    main()
