"""Export submitted records for the static workbench. Never updates scientific status."""
import argparse
import json
from pathlib import Path
from importlib.util import spec_from_file_location, module_from_spec

root = Path(__file__).resolve().parents[1]
spec = spec_from_file_location('validator', root / 'tools' / 'validate-research.py')
validator = module_from_spec(spec)
spec.loader.exec_module(validator)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    static = root / 'dist' if (root / 'dist' / 'data').is_dir() else root
    schema = json.loads((static / 'data' / 'research-tools.json').read_text(encoding='utf-8'))
    regions = {r['id'] for r in json.loads((static / 'data' / 'regions.json').read_text(encoding='utf-8'))['regions']}
    records = []
    for path in sorted((root / 'records').glob('*.json')):
        value = json.loads(path.read_text(encoding='utf-8'))
        errors = validator.validate(value, schema, regions)
        if errors:
            raise SystemExit(f'{path}: {errors}')
        records.append(value)
    if len({r['record_id'] for r in records}) != len(records):
        raise SystemExit('Duplicate record IDs')
    destination = static / 'data' / 'research-registry.json'
    existing = json.loads(destination.read_text(encoding='utf-8'))
    value = {**existing, 'records': records}
    if args.check:
        if existing != value:
            raise SystemExit('Registry is stale. Run python tools/export-research.py and commit its output.')
        print(f'Registry matches {len(records)} submitted records; no scientific status promoted.')
    else:
        destination.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        print(f'Exported {len(records)} submitted records.')


if __name__ == '__main__':
    main()
