"""Validate a partial/full article audit's structure. Never certifies scientific truth."""
import argparse,json,re
from pathlib import Path
from urllib.parse import urlparse

VERDICTS={'supported_within_scope','partially_supported','contradicted','not_established','unresolved'}
def text(v):return isinstance(v,str) and bool(v.strip()) and 'REPLACE' not in v
def https(v):
    try:
        p=urlparse(v);return p.scheme=='https' and bool(p.hostname) and not p.username and not p.password and 'REPLACE' not in v
    except (TypeError,ValueError):return False
def validate(v):
    errors=[];pending=[]
    if not isinstance(v,dict):return ['Audit must be an object'],['invalid_structure']
    if v.get('schema_version')!=1:errors.append('schema_version must be 1')
    slug=v.get('slug','')
    if not isinstance(slug,str) or not re.fullmatch('[a-z0-9]+(?:-[a-z0-9]+)*',slug):errors.append('Invalid inventory slug')
    if v.get('source_url')!='https://www.scientificsean.wiki/compounds/'+slug:errors.append('Article URL must match slug')
    for field in ('coverage','audit_scope','candidate_decision'):
        if not text(v.get(field)):errors.append('Missing '+field)
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}',v.get('reviewed_at','')):errors.append('Missing review date')
    refs=v.get('references',[]);claims=v.get('claims',[]);papers=v.get('papers',[])
    for name,rows in [('references',refs),('claims',claims),('papers',papers)]:
        if not isinstance(rows,list) or (name=='claims' and not rows) or not all(isinstance(r,dict) for r in rows):errors.append(name+' must be an object array (claims cannot be empty)')
    if errors:return errors,['invalid_structure']
    urls=[r.get('url') for r in refs];ids=[c.get('id') for c in claims]
    if not all(https(u) for u in urls) or len(set(urls))!=len(urls):errors.append('Reference URLs must be unique HTTPS URLs')
    if not all(text(i) for i in ids) or len(set(ids))!=len(ids):errors.append('Claim IDs must be unique')
    for c in claims:
        if not all(text(c.get(k)) for k in ('section','paraphrase','limitation')):errors.append('Incomplete claim text')
        if c.get('verdict') not in VERDICTS:errors.append('Invalid claim verdict')
        if not isinstance(c.get('cited_urls'),list) or any(u not in urls for u in c['cited_urls']):errors.append('Claim citations must match references; use [] for uncited claims')
        if not isinstance(c.get('source_locations'),list) or not c['source_locations'] or not all(text(x) for x in c['source_locations']):errors.append('Claim needs source inspection locations')
        if c.get('verdict')=='unresolved':pending.append('unresolved_claim')
    paper_urls=[p.get('url') for p in papers]
    if len(set(paper_urls))!=len(paper_urls):errors.append('Duplicate paper records')
    for p in papers:
        if not https(p.get('url')) or not text(p.get('finding')) or not text(p.get('access')):errors.append('Incomplete paper record')
        if not isinstance(p.get('examined'),list) or not p['examined'] or not all(text(x) for x in p['examined']):errors.append('Paper needs actual inspected sections')
        for flag in ('full_review_complete','publication_status_check_complete','supplements_review_complete'):
            if p.get(flag) is not True:pending.append(flag)
        if p.get('access')=='abstract_only':pending.append('abstract_only')
        if not text(p.get('publication_status_check')) or not text(p.get('supplement_check')):pending.append('paper_check_details_missing')
        if p.get('access_gaps')!=[]:pending.append('paper_access_gaps')
    if set(urls)!=set(paper_urls):pending.append('unreconciled_reference_inventory')
    for flag in ('claim_inventory_complete','reference_inventory_complete','all_substantive_claims_dispositioned','all_papers_verified'):
        if v.get(flag) is not True:pending.append(flag)
    if v.get('access_gaps')!=[]:pending.append('article_access_gaps')
    if (v.get('completion') is True or v.get('status')=='primary_checks_complete') and pending:errors.append('Cannot declare complete with unresolved verification gates')
    return sorted(set(errors)),sorted(set(pending))

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('file',type=Path);args=p.parse_args()
    errors,pending=validate(json.loads(args.file.read_text(encoding='utf-8')))
    print(json.dumps({'structural_errors':errors,'remaining_checks':pending,'completion_eligible_for_review':not errors and not pending,'scientific_verification':False},indent=2))
    raise SystemExit(bool(errors))
if __name__=='__main__':main()
