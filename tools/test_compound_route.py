import contextlib,copy,io,json,sys,unittest
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
from unittest.mock import patch
R=Path(__file__).resolve().parents[1];D=R/'dist' if (R/'dist/data').exists() else R
def load(name,path):
 s=spec_from_file_location(name,path);m=module_from_spec(s);s.loader.exec_module(m);return m
audit=load('compound_audit',R/'tools/compound-audit.py');client=load('agent_client',R/'tools/agent-client.py')
def read(n):return json.loads((D/'data'/n).read_text(encoding='utf-8'))
f=read('foundation.json');p=read('compound-route.json');leads=read('compound-leads.json');q=read('questions.json')['questions'];tasks=set(p['tasks'])
def fixture():
 a=json.loads((R/'templates/compound-audit.json').read_text(encoding='utf-8'));a['audit_id']='FIXTURE-CLAIM';a['claim']='Fixture only, not a clinical claim';a['intervention']={k:'Explicit unknown in this fixture' for k in a['intervention']};a['search']={'date':'2026-12-09','queries':['Fixture query'],'sources_searched':['Original fixture source'],'coverage_limits':'Fixture, not clinical research'};a['studies']=[{k:'Explicit unknown in fixture' for k in ['citation_id','intervention_identity','relationship','population_state','sample_units','design','comparator','outcome_hierarchy','effect_and_uncertainty','attrition_multiplicity','funding_conflicts','publication_status','source_access','retention','safety','limitations']}];a['studies'][0].update(citation_id='FIXTURE-DOI',relationship='same_intervention',source_access='abstract_only',url='https://example.org/original');a['synthesis']={k:'Explicit unknown in fixture' for k in a['synthesis']};a['synthesis']['retention_status']='not_measured';return a
class CompoundTests(unittest.TestCase):
 def test_incomplete_template_does_not_pass(self):
  a=json.loads((R/'templates/compound-audit.json').read_text(encoding='utf-8'));self.assertTrue(audit.validate(a,tasks))
 def test_complete_declaration_is_only_completeness(self):
  self.assertEqual(audit.validate(fixture(),tasks),[])
 def test_broad_retention_needs_specific_followup(self):
  a=fixture();a['synthesis']['retention_status']='retained_broad_claim_needs_review';errors=audit.validate(a,tasks);self.assertTrue(any('washout' in e for e in errors));self.assertTrue(any('untrained_domain' in e for e in errors))
 def test_related_compounds_access_and_duplicate_lineage(self):
  a=fixture();a['studies'][0]['relationship']='related_intervention';self.assertEqual(audit.validate(a,tasks),[])
  a['studies'].append(copy.deepcopy(a['studies'][0]));self.assertTrue(any('duplicate' in e for e in audit.validate(a,tasks)))
  a=fixture();a['studies'][0]['url']='javascript:alert(1)';self.assertTrue(audit.validate(a,tasks));a=fixture();a['studies'][0]['source_access']='reviewed';self.assertTrue(audit.validate(a,tasks))
 def test_claimed_analysis_needs_hashed_artifacts(self):
  a=fixture();a['execution_status']='analysis_run';self.assertTrue(audit.validate(a,tasks));a['analysis_artifacts']=[{'uri':'https://example.org/code','sha256':'a'*64}];self.assertEqual(audit.validate(a,tasks),[])
 def test_reference_integrity_and_no_scientific_promotion(self):
  fs={s['id']:s for s in f['studies']};ft={t['id']:t for t in f['gaps']};self.assertEqual(len(leads['leads']),16);self.assertEqual(len(tasks),16)
  for tid in tasks:
   self.assertEqual(ft[tid]['tool_id'],'compound-route');self.assertTrue(set(ft[tid]['source_ids'])<=fs.keys());self.assertEqual(ft[tid]['phase'],next(x['phase'] for x in q if x['id']==ft[tid]['target_id']))
  for c in leads['leads']:
   self.assertTrue(set(c['source_ids'])<=fs.keys());self.assertTrue(set(c['task_ids'])<=tasks);self.assertEqual(c['status'],'research_lead_not_verified_candidate')
  self.assertFalse(p['review_coverage']['complete_article_review']);self.assertTrue(all(x['status']!='verified' for x in q));self.assertEqual(fs['REF-071']['kind'],'publication_notice');self.assertEqual(fs['REF-069']['publication_status'],'correction');self.assertEqual(fs['REF-067']['kind'],'regulatory_guidance')
  self.assertFalse(any(s['hemispheres'] or s['region_slugs'] for s in f['studies'] if s['project']=='compound-route'))
  self.assertEqual(next(c for c in leads['leads'] if c['id']=='CMP-HERICIUM')['retention_status'],'decline_after_cessation')
 def test_next_attaches_protocol_without_user_form(self):
  t=next(t for t in f['gaps'] if t['id']=='FND-070');docs={'agent-state':{'work':[],'evidence':[],'reviews':[],'review_queue':[]},'questions':{'questions':q},'foundation':f,'compound-route':p};stream=io.StringIO()
  with patch.object(sys,'argv',['client','next','--model','fixture/model']),patch.object(client,'api',return_value={'login':'fixture'}),patch.object(client,'data',side_effect=lambda k:docs[k]),patch.object(client,'choose_foundation_task',return_value=t),contextlib.redirect_stdout(stream):client.main()
  result=json.loads(stream.getvalue());self.assertEqual(result['tool_protocol']['id'],'compound-route');self.assertEqual(result['foundation_task']['id'],'FND-070')
if __name__=='__main__':unittest.main()
