"""Validate saved research and export honest coverage; never fetch or infer audits."""
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / 'research' / 'sean-audit'
EXPECTED_HASH = '32ca1725b3fccbcd96d3b1a79b1ee303fa9f5845871a8bfc78ff4e0c4059a71f'


def completion_errors(record, papers):
    errors = []
    for flag in ('claim_inventory_complete', 'reference_inventory_complete',
                 'all_substantive_claims_dispositioned', 'all_papers_verified'):
        if record.get(flag) is not True:
            errors.append(flag)
    if record.get('access_gaps') != []:
        errors.append('access_gaps')
    if not record.get('claims'):
        errors.append('no_claim_records')
    for claim in record.get('claims', []):
        if not all(claim.get(k) for k in ('id', 'section', 'paraphrase', 'verdict', 'source_locations')):
            errors.append('incomplete_claim_record')
        if claim.get('verdict') == 'unresolved':
            errors.append('unresolved_claim')
    for ref in record.get('references', []):
        paper = papers.get(ref.get('url'), {})
        if not (paper.get('full_review_complete') is True
                and paper.get('publication_status_check_complete') is True
                and paper.get('supplements_review_complete') is True):
            errors.append('incomplete_paper_review')
        if paper.get('access') in (None,'abstract_only') or paper.get('access_gaps') != []:
            errors.append('paper_access_gaps')
        if not all(paper.get(k) for k in ('examined','publication_status_check','supplement_check')):
            errors.append('paper_check_details_missing')
    return sorted(set(errors))


def main():
    frozen = (ROOT / 'inventory.json').read_bytes()
    assert hashlib.sha256(frozen).hexdigest() == EXPECTED_HASH, 'Frozen inventory changed'
    inventory = json.loads(frozen)['entries']
    assert len(inventory) == len({r['url'] for r in inventory}) == 2207
    known = {r['url'].split('/')[-1] for r in inventory}
    records = {}
    for path in sorted((ROOT / 'entries').glob('*.json')):
        rec = json.loads(path.read_text(encoding='utf-8'))
        slug = rec['slug']
        assert slug in known and path.stem == slug and slug not in records
        assert rec['source_url'] == 'https://www.scientificsean.wiki/compounds/' + slug
        records[slug] = rec
    papers = {p['url']: p for p in json.loads((ROOT / 'papers.json').read_text(encoding='utf-8'))}
    rows = []
    for entry in inventory:
        slug = entry['url'].split('/')[-1]
        rec = records.get(slug)
        blockers = completion_errors(rec, papers) if rec else ['not_started']
        if rec and rec.get('status') == 'primary_checks_complete':
            assert not blockers, f'False completion rejected: {slug}: {blockers}'
        rows.append(dict(name=entry['name'], url='https://www.scientificsean.wiki'+entry['url'],
                         status='complete' if not blockers else ('in_progress' if rec else 'not_started'),
                         public_article_read=bool(rec and rec.get('public_article_read')),
                         captured_reference_links=len(rec.get('references', [])) if rec else 0,
                         captured_claim_records=len(rec.get('claims', [])) if rec else 0,
                         blockers='; '.join(blockers)))
    with (ROOT / 'article-ledger.csv').open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    totals = dict(inventory_entries=len(rows), initial_public_article_readings=sum(r['public_article_read'] for r in rows),
                  in_progress=sum(r['status']=='in_progress' for r in rows),
                  not_started=sum(r['status']=='not_started' for r in rows),
                  completed=sum(r['status']=='complete' for r in rows),
                  captured_reference_links=sum(r['captured_reference_links'] for r in rows),
                  captured_claim_records=sum(r['captured_claim_records'] for r in rows),
                  source_review_records=len(papers))
    (ROOT / 'status.json').write_text(json.dumps(totals, indent=2)+'\n', encoding='utf-8')
    table = '\n'.join(f'| {k.replace("_", " ")} | {v:,} |' for k,v in totals.items())
    report = ('# ScientificSean audit checkpoint\n\n9 December 2026. **Incomplete.** '
              'Scope: every cited paper and every substantive claim across all 2,207 entries.\n\n'
              '| Coverage measure | Count |\n|---|---:|\n'+table+'\n\n'
              'Captured links are not unique verified papers. Claim records are not a complete claim inventory. '
              'Initial public-text reading is separate from full UI coverage and paper verification. Counts never change site scientific progress.\n\n'
              'The complete entry list and per-entry blockers are in [article-ledger.csv](article-ledger.csv). '
              'Original review notes are in `entries/`; publication checks are in [papers.json](papers.json). '
              'The required standard is in [PROTOCOL.md](PROTOCOL.md).\n\n'
              'Known access limits include account-only article sections, paywalled papers and retrieval failures. '
              'No paper is marked verified solely because its abstract or search excerpts were read. '
              'The remaining articles require actual reading and claim extraction; they are not implicitly screened.\n')
    (ROOT / 'STATUS.md').write_text(report, encoding='utf-8')
    print(json.dumps(totals))


if __name__ == '__main__':
    main()
