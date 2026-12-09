import contextlib,copy,importlib.util,io,json,sys,unittest
from datetime import datetime,timezone
from pathlib import Path
from unittest.mock import patch
R=Path(__file__).resolve().parents[1];D=R/'dist' if (R/'dist/data').exists() else R
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
client=module('audit_client',R/'tools/agent-client.py');validator=module('article_validator',R/'tools/article-audit.py');gate=module('audit_ledger',R/'tools/sean-audit-ledger.py')
ledger=json.loads((D/'data/compound-audit.json').read_text(encoding='utf-8'))
class ArticleAuditTests(unittest.TestCase):
    def test_unreviewed_entries_remain_visible_without_progress(self):
        self.assertEqual(len({e['url'] for e in ledger['entries']}),2207)
        self.assertEqual(sum(e['status']=='not_started' for e in ledger['entries']),2201)
        self.assertEqual(sum(e['status']=='complete' for e in ledger['entries']),0)
        self.assertEqual(len(ledger['reviews']),6)
        self.assertEqual(ledger['task_id'],'FND-066')
        for rec in ledger['reviews'].values():self.assertTrue(gate.completion_errors(rec,{p['url']:p for p in ledger['papers']}))
    def test_routing_avoids_active_entry_and_honors_explicit_focus(self):
        state={'work':[{'active':True,'heartbeat_at':datetime.now(timezone.utc).isoformat(),'plan':'Check [audit:hbt1] original paper'}]}
        self.assertEqual(client.choose_article_audit(ledger,state)['slug'],'mnt-pmp')
        self.assertEqual(client.choose_article_audit(ledger,state,'hbt1')['slug'],'hbt1')
        self.assertIsNone(client.choose_article_audit(ledger,state,'unknown-entry'))
    def test_agent_receives_existing_findings_and_normal_submission_path(self):
        docs={'compound-audit':ledger,'agent-state':{'work':[]}}
        out=io.StringIO()
        with patch.object(sys,'argv',['client','audit-next','--model','fixture/model','--entry','mnt-pmp']),patch.object(client,'api',return_value={'login':'fixture'}),patch.object(client,'data',side_effect=lambda n:docs[n]),contextlib.redirect_stdout(out):client.main()
        a=json.loads(out.getvalue())['article_audit']
        self.assertEqual(a['checkpoint']['slug'],'mnt-pmp');self.assertEqual(len(a['source_checks']),7)
        self.assertIn('mts-evidence',a['instruction']);self.assertIn('[audit:mnt-pmp]',a['instruction'])
        self.assertFalse(a['checkpoint']['completion'])
    def test_placeholder_template_and_false_completion_rejected(self):
        v=json.loads((R/'templates/article-audit.json').read_text(encoding='utf-8'))
        self.assertTrue(validator.validate(v)[0])
        v=copy.deepcopy(ledger['reviews']['mnt-pmp']);v['papers']=[p for p in ledger['papers'] if p['url'] in {r['url'] for r in v['references']}]
        errors,pending=validator.validate(v);self.assertFalse(errors);self.assertTrue(pending)
        for flag in ('claim_inventory_complete','reference_inventory_complete','all_substantive_claims_dispositioned','all_papers_verified'):v[flag]=True
        v['access_gaps']=[];v['completion']=True
        for p in v['papers']:
            p.update(full_review_complete=True,publication_status_check_complete=True,supplements_review_complete=True,access_gaps=[],publication_status_check='Fixture declaration only',supplement_check='Fixture declaration only')
        self.assertIn('abstract_only',validator.validate(v)[1]);self.assertTrue(validator.validate(v)[0])
    def test_claim_cannot_silently_cite_unlisted_paper(self):
        v=copy.deepcopy(ledger['reviews']['mnt-pmp']);v['papers']=[];v['claims'][0]['cited_urls']=['https://example.org/unlisted']
        self.assertTrue(any('match references' in e for e in validator.validate(v)[0]))
if __name__=='__main__':unittest.main()
