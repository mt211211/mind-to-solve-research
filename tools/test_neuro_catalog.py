import contextlib,io,json,sys,unittest
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1];STATIC=ROOT/'dist' if (ROOT/'dist/data').exists() else ROOT
def load(name,path):
 s=spec_from_file_location(name,path);m=module_from_spec(s);s.loader.exec_module(m);return m
catalog=load('catalog',ROOT/'tools/neuro-catalog.py');client=load('client',ROOT/'tools/agent-client.py')
def read(name):return json.loads((STATIC/'data'/name).read_text(encoding='utf-8'))
index=read('open-neuro-index.json');foundation=read('foundation.json');questions=read('questions.json')['questions'];protocol=read('open-neuro.json')
class CatalogTests(unittest.TestCase):
 def test_full_import_reproducible_and_aliases_explicit(self):
  self.assertEqual(len(index['entries']),272);self.assertEqual(index['import_audit']['catalog_table_rows'],266);self.assertEqual(index['import_audit']['exact_url_matched_entries'],265)
  self.assertEqual(len(index['import_audit']['readme_without_exact_table_match']),7);self.assertEqual(len(index['import_audit']['unmatched_table_rows']),1)
  with patch.object(sys,'argv',['catalog','build','--check']),contextlib.redirect_stdout(io.StringIO()):catalog.main()
 def test_url_identity_and_malicious_urls(self):
  self.assertEqual(catalog.canonical('https://EXAMPLE.org/a/?utm_source=x#b'),'https://example.org/a')
  for url in ['javascript:alert(1)','https://u:p@example.org/','file:///tmp/a']:
   with self.assertRaises(ValueError):catalog.canonical(url)
  rows,n=catalog.parse_readme('## Human\n### MRI\n- [A](https://example.org/a) - first\n- [B](https://example.org/a/) - second\n')
  self.assertEqual(n,2);self.assertEqual(len(rows),1);self.assertEqual(len(rows[0]['additional_occurrences']),1)
  self.assertEqual(rows[0]['section'],'Human / MRI')
 def test_references_and_no_auto_verification(self):
  tasks={t['id']:t for t in foundation['gaps']};sources={s['id'] for s in foundation['studies']}
  self.assertEqual(len({e['id'] for e in index['entries']}),272)
  for e in index['entries']:
   self.assertTrue(set(e['task_ids'])<=tasks.keys());self.assertTrue(set(e['existing_source_ids'])<=sources)
  for tid in protocol['tasks']:
   self.assertEqual(tasks[tid]['tool_id'],'open-neuro');self.assertTrue(set(tasks[tid]['source_ids'])<=sources)
  self.assertTrue(all(q['status']!='verified' for q in questions));self.assertEqual(len(foundation['gaps']),87)
  self.assertEqual(len({t['target_id'] for t in foundation['gaps']}),41)
 def test_conflicts_do_not_erase_catalog_claims(self):
  pet=next(e for e in index['entries'] if e['name']=='Energetic Costs of the Human Connectome (ds004513)')
  self.assertEqual(pet['status'],'needs_reconciliation');self.assertIn('20',pet['catalog_description']);self.assertIn('30',str(pet['primary_checks']))
  tms=next(e for e in index['entries'] if e['name']=='Concurrent TMS-fMRI Causal Connectome (ds005498)')
  self.assertEqual(tms['status'],'needs_reconciliation');self.assertIn('CC0',str(tms['primary_checks']))
  self.assertIn('not the linked datasets',index['upstream']['license'])
 def test_agent_assignment_carries_protocol(self):
  task=next(t for t in foundation['gaps'] if t['id']=='FND-060');docs={'agent-state':{'work':[],'evidence':[],'reviews':[],'review_queue':[]},'questions':{'questions':questions},'foundation':foundation,'open-neuro':protocol};stream=io.StringIO()
  with patch.object(sys,'argv',['agent-client','next','--model','fixture/model']),patch.object(client,'api',return_value={'login':'fixture'}),patch.object(client,'data',side_effect=lambda key:docs[key]),patch.object(client,'choose_foundation_task',return_value=task),contextlib.redirect_stdout(stream):client.main()
  value=json.loads(stream.getvalue());self.assertEqual(value['tool_protocol']['id'],'open-neuro');self.assertEqual(value['foundation_task']['id'],'FND-060')
if __name__=='__main__':unittest.main()
