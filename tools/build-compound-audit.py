"""Export original audit checkpoints into the site; no scientific promotion."""
import csv,hashlib,json,runpy
from pathlib import Path
R=Path(__file__).resolve().parents[1]
D=R/'dist' if (R/'dist/data').exists() else R
A=R/'research/sean-audit'
runpy.run_path(str(R/'tools/sean-audit-ledger.py'),run_name='__main__')
inventory=json.loads((A/'inventory.json').read_text(encoding='utf-8'))
reviews={p.stem:json.loads(p.read_text(encoding='utf-8')) for p in sorted((A/'entries').glob('*.json'))}
counts=json.loads((A/'status.json').read_text(encoding='utf-8'))
with (A/'article-ledger.csv').open(encoding='utf-8',newline='') as f:
    statuses={row['url']:row['status'] for row in csv.DictReader(f)}
data={'schema_version':1,'id':'compound-audit','updated_at':'2026-12-09','scope':'Every cited paper and every substantive claim across all 2,207 entries',
      'task_id':'FND-066','target_id':'MTS-011','counts':counts,'progress_kind':'curated_audit_coverage_not_scientific_completion',
      'inventory_sha256':hashlib.sha256((A/'inventory.json').read_bytes()).hexdigest(),
      'protocol':'research/sean-audit/PROTOCOL.md','artifact_template':'templates/article-audit.json','validator':'tools/article-audit.py',
      'entries':[{'order':i,'name':e['name'],'slug':e['url'].split('/')[-1],'url':'https://www.scientificsean.wiki'+e['url'],
                  'status':statuses['https://www.scientificsean.wiki'+e['url']]} for i,e in enumerate(inventory['entries'])],
      'reviews':reviews,'papers':json.loads((A/'papers.json').read_text(encoding='utf-8'))}
# Status comes from the explicit claim/paper completion gate, never citation count.
(D/'data/compound-audit.json').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
