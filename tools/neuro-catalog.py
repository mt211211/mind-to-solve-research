"""Reproducible, offline discovery-catalog import; never downloads neurodata."""
import argparse
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import urlsplit,urlunsplit,parse_qsl,urlencode

ROOT=Path(__file__).resolve().parents[1]
STATIC=ROOT/'dist' if (ROOT/'dist/data').exists() else ROOT
PIN='5806a35c6c30137a7ecaf425eb400dcdf1e85108'
LINK=re.compile(r'\[([^\]]+)\]\((https?://[^)]+)\)')

def canonical(url):
    u=urlsplit(url)
    if u.scheme not in ('https','http') or not u.hostname or u.username or u.password:raise ValueError('Unsafe resource URL')
    query=urlencode(sorted((k,v) for k,v in parse_qsl(u.query) if not k.lower().startswith('utm_') and k!='googsrc'))
    return urlunsplit((u.scheme,u.netloc.lower(),u.path.rstrip('/') or '/',query,''))

def parse_readme(text):
    headings=[];entries=[];unparsed=[]
    for line_number,line in enumerate(text.splitlines(),1):
        match=re.match(r'^(#{2,4}) (.+)$',line)
        if match:
            depth=len(match[1])-2;headings=headings[:depth]+[match[2]]
        if not line.startswith('- [') or '](#' in line:continue
        match=re.match(r'^- \[([^\]]+)\]\((https?://[^)]+)\)\s+-\s+(.+)$',line)
        if not match:unparsed.append(line_number);continue
        name,url,summary=match.groups();section=' / '.join(headings)
        if section=='Related Awesome Lists':continue
        key=canonical(url)
        entries.append({'id':'NDR-'+hashlib.sha256(key.encode()).hexdigest()[:12],'name':name,'url':url,'canonical_url':key,'section':section,'catalog_description':summary,'readme_line':line_number})
    if unparsed:raise ValueError('Unparsed resource rows at lines '+str(unparsed))
    # Preserve repeated occurrences and aliases rather than double-counting URLs.
    merged={}
    for row in entries:
        if row['canonical_url'] in merged:
            merged[row['canonical_url']].setdefault('additional_occurrences',[]).append(row)
        else:merged[row['canonical_url']]=row
    return list(merged.values()),len(entries)

def parse_table(text):
    rows=[];headings=[]
    for number,line in enumerate(text.splitlines(),1):
        m=re.match(r'^(#{2,4}) (.+)$',line)
        if m:headings=headings[:len(m[1])-2]+[m[2]]
        if not line.startswith('| ['):continue
        cells=[c.strip() for c in line.strip().strip('|').split('|')]
        first=LINK.search(cells[0]);last=LINK.search(cells[-1])
        if not first or not last:raise ValueError('Malformed catalog row '+str(number))
        rows.append({'name':first[1],'url':first[2],'access_url':last[2],'section':' / '.join(headings),'reported_scope':cells[1] if len(cells)>1 else '',
                     'reported_format':cells[-4],'reported_size':cells[-3],'reported_access':cells[-2],'catalog_line':number})
    return rows

def build(readme,catalog,foundation):
    entries,occurrences=parse_readme(readme);rows=parse_table(catalog);by_url={}
    for row in rows:by_url.setdefault(canonical(row['url']),[]).append(row)
    used=set();duplicates=[]
    for entry in entries:
        matches=by_url.get(entry['canonical_url'],[])
        entry['table_records']=matches
        for row in matches:used.add(row['catalog_line'])
        if len(matches)>1:duplicates.append({'entry_id':entry['id'],'rows':[r['catalog_line'] for r in matches]})
        section=entry['section'];entry['role']='human' if section.startswith('Human /') else 'comparative' if section.startswith(('Non-Human','Other Mammals','Rodent','Other Model')) else 'in_vitro' if section=='Organoids & In Vitro' else 'mixed_or_infrastructure'
        entry['kind']='archive' if section=='Data Repositories & Archives' else 'tool_or_standard' if section=='Standards & Tools' else 'dataset_or_collection'
        entry['status']='discovery_only';entry['existing_source_ids']=[];entry['task_ids']=['FND-053']
        for source in foundation['studies']:
            for field in ['url','data_url']:
                try:matches_source=canonical(source.get(field,''))==entry['canonical_url']
                except ValueError:matches_source=False
                if matches_source and source['id'] not in entry['existing_source_ids']:entry['existing_source_ids'].append(source['id'])
        if entry['existing_source_ids']:entry['status']='existing_foundation_link'
    missing=[{'id':e['id'],'name':e['name'],'readme_line':e['readme_line']} for e in entries if not e['table_records']]
    return {'schema_version':1,'id':'open-neuro-index','updated_at':'2026-12-09','upstream':{'repository':'https://github.com/dmarzzz/awesome-open-neuro-data','commit':PIN,'license':'CC0-1.0 for the list, not the linked datasets','readme_sha256':hashlib.sha256(readme.encode()).hexdigest(),'catalog_sha256':hashlib.sha256(catalog.encode()).hexdigest()},
            'interpretation':'Discovery records preserve the list author’s claims. Primary checks and discrepancies are separate; inclusion is not scientific validation, complete coverage, current access approval or permission to reuse data.',
            'import_audit':{'readme_resource_occurrences':occurrences,'unique_resource_urls':len(entries),'catalog_table_rows':len(rows),'exact_url_matched_entries':len(entries)-len(missing),'readme_without_exact_table_match':missing,'unmatched_table_rows':[r for r in rows if r['catalog_line'] not in used],'duplicate_table_matches':duplicates},'entries':entries}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('command',choices=['build','inspect']);p.add_argument('--entry');p.add_argument('--query',default='');p.add_argument('--check',action='store_true');a=p.parse_args()
    if a.command=='inspect':
        index=json.loads((STATIC/'data/open-neuro-index.json').read_text(encoding='utf-8'))
        rows=[r for r in index['entries'] if (not a.entry or r['id']==a.entry) and a.query.lower() in (r['name']+' '+r['section']).lower()]
        if not rows:p.error('No matching catalog entry')
        print(json.dumps({'status':'research_plan_not_execution','entries':rows[:20],'matches':len(rows),'protocol':'data/open-neuro.json','instruction':'Check original versioned sources and terms before analysis. Use the linked FND task and normal evidence/review intake; no automatic download or account creation.'},ensure_ascii=False,indent=2));return
    source=ROOT/'tools/catalog-inputs'
    foundation=json.loads((STATIC/'data/foundation.json').read_text(encoding='utf-8'))
    index=build((source/'awesome-open-neuro-data-README.md').read_text(encoding='utf-8'),(source/'awesome-open-neuro-data-catalog.md').read_text(encoding='utf-8'),foundation)
    # Reviewed additions are kept separately from the reproducible upstream import.
    review_path=STATIC/'data/open-neuro-reviews.json'
    if review_path.exists():
        reviews=json.loads(review_path.read_text(encoding='utf-8'))
        for entry in index['entries']:
            if entry['name'] in reviews['entries']:entry.update(reviews['entries'][entry['name']])
        index['primary_review_note']=reviews['scope']
    path=STATIC/'data/open-neuro-index.json';result=json.dumps(index,ensure_ascii=False,indent=2)+'\n'
    if a.check:
        if not path.exists() or path.read_text(encoding='utf-8')!=result:raise SystemExit('Catalog rebuild differs from the checked-in index')
    else:path.write_text(result,encoding='utf-8')
    print(json.dumps(index['import_audit'],ensure_ascii=False,indent=2))

if __name__=='__main__':main()
