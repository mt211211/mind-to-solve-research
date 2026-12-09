"""Offline Allen integration checks; fixture results are not atlas discoveries."""
import contextlib
import copy
from importlib.util import spec_from_file_location,module_from_spec
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import sys

ROOT=Path(__file__).resolve().parents[1];STATIC=ROOT/'dist' if (ROOT/'dist/data').exists() else ROOT
def load(name,path):
 s=spec_from_file_location(name,path);m=module_from_spec(s);s.loader.exec_module(m);return m
audit=load('allen_audit',ROOT/'tools/allen-brain-client.py');client=load('agent_client',ROOT/'tools/agent-client.py')
read=lambda n:json.loads((STATIC/'data'/n).read_text(encoding='utf-8'))
protocol=read('allen-brain.json');foundation=read('foundation.json');questions=read('questions.json')['questions'];regions=read('regions.json')['regions']
def file(kind,name,size):
 p=f'{kind}/WHB-taxonomy/20240330/{name}'
 return {'version':'20240330','relative_path':p,'url':'https://allen-brain-cell-atlas.s3.us-west-2.amazonaws.com/'+p,'size':size,'file_hash':'a'*32}
def fixture():
 return {'version':'20240330','resource_uri':'s3://allen-brain-cell-atlas/','file_listing':{'WHB-taxonomy':{'metadata':{'a':{'files':{'csv':file('metadata','a.csv',30)}}},'expression_matrices':{'b':{'files':{'h5ad':file('expression_matrices','b.h5ad',3_000_000_000)}}}}}}

class AllenTests(unittest.TestCase):
 def test_manifest_bounds_without_downloading_large_matrices(self):
  result=audit.inspect_manifest(fixture(),'WHB-taxonomy',100)
  self.assertEqual(result['status'],'metadata_plan_only_no_download');self.assertEqual(result['declared_file_count'],2);self.assertEqual(result['planned_bytes'],30)
  self.assertEqual(len(result['planned_metadata_files']),1);self.assertTrue(result['planned_metadata_files'][0].startswith('metadata/'))
  self.assertIn('unspecified',result['files'][0]['upstream_hash_algorithm'])

 def test_origins_traversal_versions_and_names_rejected(self):
  for field,value in [('url','https://untrusted.example/a.csv'),('relative_path','metadata/../a.csv'),('size',-1),('version','latest')]:
   data=fixture();data['file_listing']['WHB-taxonomy']['metadata']['a']['files']['csv'][field]=value
   with self.assertRaises(ValueError):audit.inspect_manifest(data,'WHB-taxonomy')
  with self.assertRaises(ValueError):audit.inspect_manifest(fixture(),'WHB')
  bad=fixture();bad['version']='latest'
  with self.assertRaises(ValueError):audit.inspect_manifest(bad,'WHB-taxonomy')

 def test_metadata_preserves_missing_hemisphere_and_sample_units(self):
  with tempfile.TemporaryDirectory() as tmp:
   p=Path(tmp)/'fixture.csv';p.write_text('donor,hemisphere,cell\nd1,L,c1\nd1,unknown,c2\nd2,,c3\n',encoding='utf-8')
   report=audit.inspect_csv(p,['donor','hemisphere','cell'])
   self.assertEqual(report['rows_read'],3);self.assertEqual(report['columns']['donor']['distinct_nonmissing_values'],2)
   self.assertEqual(report['columns']['cell']['distinct_nonmissing_values'],3);self.assertEqual(report['columns']['hemisphere']['missing_rows'],2)
   self.assertNotIn('"d1"',json.dumps(report));self.assertFalse(report['limited'])
   self.assertTrue(audit.inspect_csv(p,['donor'],max_rows=1)['limited'])
   with self.assertRaises(ValueError):audit.inspect_csv(p,['missing'])

 def test_resources_keep_scope_and_existing_credit(self):
  self.assertEqual(len(protocol['resources']),14);self.assertEqual(len(protocol['tasks']),12)
  ids={s['id'] for s in foundation['studies']};tasks={t['id']:t for t in foundation['gaps']};rids={r['id'] for r in protocol['resources']}
  for r in protocol['resources']:
   self.assertTrue(set(r['source_ids'])<=ids);self.assertTrue(set(r['task_ids'])<=tasks.keys());self.assertTrue(r['terms'] and r['missing'])
  for t in protocol['tasks']:
   self.assertEqual(tasks[t]['tool_id'],'allen-brain');self.assertTrue(set(tasks[t]['resource_ids'])<=rids)
  for region in regions:
   for rid in region['allen_resource_ids']:
    r=next(r for r in protocol['resources'] if r['id']==rid);self.assertIn('human',r['species']);self.assertTrue('all' in r['region_slugs'] or region['slug'] in r['region_slugs'])
  self.assertTrue(all(q['status']!='verified' for q in questions))
  thalamus=next(r for r in regions if r['id']=='LH-THALAMUS')
  self.assertNotIn('allen-human-cortex',thalamus['allen_resource_ids'])
  self.assertNotIn('allen-synphys',thalamus['allen_resource_ids'])
  self.assertNotIn('allen-asap',thalamus['allen_resource_ids'])
  self.assertEqual(len([s for s in foundation['studies'] if s.get('doi')=='10.1126/science.add7046']),1)

 def test_assignment_includes_release_scope_protocol(self):
  task=next(t for t in foundation['gaps'] if t['id']=='FND-048');docs={'agent-state':{'work':[],'evidence':[],'reviews':[],'review_queue':[]},'questions':{'questions':questions},'foundation':foundation,'allen-brain':protocol}
  stream=io.StringIO()
  with patch.object(sys,'argv',['agent-client','next','--model','fixture/model']),patch.object(client,'api',return_value={'login':'fixture'}),patch.object(client,'data',side_effect=lambda key:docs[key]),patch.object(client,'choose_foundation_task',return_value=task),contextlib.redirect_stdout(stream):client.main()
  value=json.loads(stream.getvalue());self.assertEqual(value['tool_protocol']['id'],'allen-brain');self.assertEqual(value['foundation_task']['resource_ids'],['allen-synphys'])

 def test_terms_and_known_discrepancies_not_silently_resolved(self):
  self.assertIn('non-commercial',protocol['licensing']);self.assertIn('BSD-3-Clause',protocol['licensing'])
  self.assertEqual(protocol['known_discrepancies'][0]['task_id'],'FND-045');self.assertIn('963,299',protocol['known_discrepancies'][0]['issue'])

if __name__=='__main__':unittest.main()
