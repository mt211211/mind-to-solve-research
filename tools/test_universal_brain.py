"""Offline protocol/routing/resource tests. No model inference is claimed."""
import contextlib
from importlib.util import spec_from_file_location, module_from_spec
import io
import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
STATIC=ROOT/'dist' if (ROOT/'dist').exists() else ROOT
def module(name,path):
    spec=spec_from_file_location(name,path);value=module_from_spec(spec);spec.loader.exec_module(value);return value
adapter=module('ubm_client',ROOT/'tools/universal-brain-client.py')
client=module('agent_client',ROOT/'tools/agent-client.py')
protocol=json.loads((STATIC/'data/universal-brain.json').read_text(encoding='utf-8'))
foundation=json.loads((STATIC/'data/foundation.json').read_text(encoding='utf-8'))
questions=json.loads((STATIC/'data/questions.json').read_text(encoding='utf-8'))['questions']
REV='a'*40  # Fixture only; never submitted or reported as a real checkpoint.

class IntegrationTests(unittest.TestCase):
    def test_protocol_is_honest_about_available_models_and_license(self):
        self.assertEqual(protocol['status'],'experimental_integration_unbenchmarked')
        self.assertEqual(protocol['licenses']['weights'],'CC-BY-NC-4.0')
        self.assertIn('subset',protocol['reported_evidence']['training'])
        self.assertIn('coming soon',protocol['reported_evidence']['benchmark'])
        self.assertEqual(protocol['source']['code_commit'],adapter.CODE_REVISION)
        self.assertTrue(all(t['tool_id']=='universal-brain' and t['source_ids']==['REF-038'] for t in foundation['gaps'] if t['id'] in protocol['tasks']))

    def test_plan_has_no_inference_or_metrics(self):
        plan=adapter.make_plan('eeg',REV,[0],8)
        self.assertEqual(plan['status'],'planned_not_run')
        self.assertNotIn('metrics',plan)
        self.assertEqual(adapter.make_plan('fmri',REV,[0],16)['adapter_execution'],'upstream tutorial required for fMRI surface parcellation')

    def test_invalid_resource_or_mutable_revision_rejected(self):
        for device,revision,starts,duration in [('eeg','main',[0],8),('eeg','v0.1',[0],8),('eeg',REV,[0]*5,8),('eeg',REV,[float('nan')],8),('eeg',REV,[0],32),('eeg',REV,[0],float('inf'))]:
            with self.assertRaises(ValueError):adapter.make_plan(device,revision,starts,duration)

    def test_cli_plan_runs_without_model_dependencies_or_network(self):
        run=subprocess.run([sys.executable,str(ROOT/'tools/universal-brain-client.py'),'--revision',REV],capture_output=True,text=True,check=True)
        self.assertEqual(json.loads(run.stdout)['status'],'planned_not_run')

    def test_execution_needs_explicit_resource_flags_before_imports(self):
        run=subprocess.run([sys.executable,str(ROOT/'tools/universal-brain-client.py'),'--revision',REV,'--run'],capture_output=True,text=True)
        self.assertNotEqual(run.returncode,0)
        self.assertIn('explicit model/template download allowance',run.stderr)

    def test_agent_assignment_attaches_protocol_without_manual_fields(self):
        task=next(t for t in foundation['gaps'] if t['id']=='FND-038')
        docs={'agent-state':{'work':[],'evidence':[],'reviews':[],'review_queue':[]},'questions':{'questions':questions},'foundation':foundation,'universal-brain':protocol}
        out=io.StringIO()
        with patch.object(sys,'argv',['agent-client','next','--model','fixture/model']),patch.object(client,'api',return_value={'login':'fixture'}),patch.object(client,'data',side_effect=lambda key:docs[key]),patch.object(client,'choose_foundation_task',return_value=task),contextlib.redirect_stdout(out):
            client.main()
        assigned=json.loads(out.getvalue())
        self.assertEqual(assigned['foundation_task']['id'],'FND-038')
        self.assertEqual(assigned['tool_protocol']['id'],'universal-brain')
        self.assertEqual(assigned['starting_studies'][0]['code_commit'],adapter.CODE_REVISION)

if __name__=='__main__':unittest.main()
