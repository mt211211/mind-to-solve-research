"""Read-only Allen resource planning and local metadata inspection for agents.

No network requests, package installs, notebook execution or scientific promotion.
"""
import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
from urllib.parse import urlparse

ROOT=Path(__file__).resolve().parents[1]
STATIC=ROOT/'dist' if (ROOT/'dist/data').exists() else ROOT
MAX_BYTES=16*1024*1024


def sha256(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
    return h.hexdigest()


def inspect_manifest(manifest,directory,budget=5_000_000):
    if not isinstance(manifest,dict) or not re.fullmatch(r'\d{8}',str(manifest.get('version',''))):
        raise ValueError('An explicit dated ABC release manifest is required')
    if manifest.get('resource_uri')!='s3://allen-brain-cell-atlas/':
        raise ValueError('Unexpected atlas bucket; inspect its source separately')
    if directory not in manifest.get('file_listing',{}):
        raise ValueError('Directory is absent from this exact manifest; do not substitute a similar name')
    if not isinstance(budget,int) or not 0<budget<=MAX_BYTES:
        raise ValueError('Use a bounded metadata budget between 1 byte and 16 MiB')
    files=[]
    def walk(value,depth=0):
        if depth>15:raise ValueError('Manifest nesting exceeds inspection limit')
        if isinstance(value,dict):
            if 'relative_path' in value and 'file_hash' in value:
                rel=value['relative_path'];url=value.get('url','');size=value.get('size')
                if not isinstance(rel,str) or '\\' in rel or '..' in PurePosixPath(rel).parts or rel.startswith('/'):
                    raise ValueError('Unsafe manifest relative path')
                parsed=urlparse(url)
                if parsed.scheme!='https' or parsed.hostname!='allen-brain-cell-atlas.s3.us-west-2.amazonaws.com' or parsed.username or parsed.password:
                    raise ValueError('Unexpected manifest file origin')
                if parsed.path.lstrip('/')!=rel or parsed.query or parsed.fragment:
                    raise ValueError('Manifest URL and relative path disagree')
                if not isinstance(size,int) or isinstance(size,bool) or size<0:
                    raise ValueError('Invalid manifest file size')
                if not re.fullmatch(r'\d{8}',str(value.get('version',''))):
                    raise ValueError('File release version missing')
                if not isinstance(value['file_hash'],str) or not value['file_hash']:
                    raise ValueError('Upstream file hash missing')
                kind=PurePosixPath(rel).parts[0]
                files.append({'relative_path':rel,'url':url,'bytes':size,'file_version':value['version'],
                              'upstream_file_hash':value['file_hash'],'upstream_hash_algorithm':'unspecified; resolve from the source manifest/cache documentation',
                              'eligible_for_metadata_plan':kind=='metadata' and size<=budget})
                if len(files)>50_000:raise ValueError('Too many manifest files for a bounded audit')
            else:
                for child in value.values():walk(child,depth+1)
        elif isinstance(value,list):
            for child in value:walk(child,depth+1)
    walk(manifest['file_listing'][directory])
    planned=[];remaining=budget
    for item in sorted(files,key=lambda x:(x['bytes'],x['relative_path'])):
        if item['eligible_for_metadata_plan'] and item['bytes']<=remaining:
            planned.append(item['relative_path']);remaining-=item['bytes']
    return {'status':'metadata_plan_only_no_download','manifest_version':manifest['version'],'directory':directory,
            'declared_file_count':len(files),'declared_bytes':sum(x['bytes'] for x in files),
            'metadata_budget_bytes':budget,'planned_bytes':budget-remaining,'planned_metadata_files':planned,
            'files':files,'warning':'Manifest inspection does not verify remote contents, licences, biological coverage or successful download.'}


def inspect_csv(path,columns,max_rows=100_000):
    if not path.is_file() or path.stat().st_size>MAX_BYTES:raise ValueError('Use an existing permitted CSV of at most 16 MiB')
    if not columns or len(columns)>10:raise ValueError('Select 1-10 explicit scope columns')
    if not 1<=max_rows<=100_000:raise ValueError('Row budget must be 1-100000')
    missing=Counter();unique={k:set() for k in columns};rows=0;limited=False
    csv.field_size_limit(1_000_000)
    with path.open(encoding='utf-8-sig',newline='') as stream:
        reader=csv.DictReader(stream)
        if not reader.fieldnames or not set(columns)<=set(reader.fieldnames):raise ValueError('Selected columns are missing; explicitly reconcile release column names')
        if len(reader.fieldnames)!=len(set(reader.fieldnames)):raise ValueError('Duplicate CSV columns make the scope audit ambiguous')
        for row in reader:
            if rows>=max_rows:limited=True;break
            rows+=1
            for col in columns:
                value=(row.get(col) or '').strip()
                if value.lower() in ('','unknown','na','n/a','none','null','nan'):missing[col]+=1
                else:unique[col].add(value)
    # No actual donor IDs or cell values leave the local file; output counts only.
    return {'status':'bounded_metadata_audit_not_biological_validation','input_sha256':sha256(path),'rows_read':rows,'limited':limited,
            'columns':{c:{'distinct_nonmissing_values':len(unique[c]),'missing_rows':missing[c]} for c in columns},
            'scope':'Explicit CSV rows/columns only. Distinct cells, specimens and donors are different units. Missing hemisphere values cannot establish bilateral coverage.'}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='command',required=True)
    catalog=sub.add_parser('catalog');catalog.add_argument('--resource')
    manifest=sub.add_parser('manifest');manifest.add_argument('--file',type=Path,required=True);manifest.add_argument('--directory',required=True);manifest.add_argument('--max-bytes',type=int,default=5_000_000)
    coverage=sub.add_parser('coverage');coverage.add_argument('--file',type=Path,required=True);coverage.add_argument('--columns',nargs='+',required=True);coverage.add_argument('--max-rows',type=int,default=100_000)
    args=parser.parse_args()
    try:
        if args.command=='catalog':
            data=json.loads((STATIC/'data/allen-brain.json').read_text(encoding='utf-8'))
            rows=[r for r in data['resources'] if not args.resource or r['id']==args.resource]
            if not rows:raise ValueError('Unknown resource ID')
            result={'status':data['status'],'resources':rows,'code_pins':data['code_pins'],'agent_workflow':data['agent_workflow']}
        elif args.command=='manifest':
            if not args.file.is_file() or args.file.stat().st_size>MAX_BYTES:raise ValueError('Use a local manifest no larger than 16 MiB')
            result=inspect_manifest(json.loads(args.file.read_text(encoding='utf-8')),args.directory,args.max_bytes)
            result['manifest_sha256']=sha256(args.file)
        else:result=inspect_csv(args.file,args.columns,args.max_rows)
    except (ValueError,OSError,csv.Error,RecursionError) as error:parser.error(str(error))
    print(json.dumps(result,ensure_ascii=False,indent=2))


if __name__=='__main__':main()
