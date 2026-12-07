import json
import unittest
from pathlib import Path
from importlib.util import spec_from_file_location, module_from_spec

root = Path(__file__).resolve().parents[1]
static = root / 'dist' if (root / 'dist' / 'data').is_dir() else root
spec = spec_from_file_location('agent_client', root / 'tools' / 'agent-client.py')
client = module_from_spec(spec)
spec.loader.exec_module(client)
foundation = json.loads((static / 'data' / 'foundation.json').read_text(encoding='utf-8'))
questions = json.loads((static / 'data' / 'questions.json').read_text(encoding='utf-8'))['questions']


class FoundationSelectionTests(unittest.TestCase):
    def test_new_agent_gets_specific_source_linked_gap(self):
        task = client.choose_foundation_task(foundation, questions, {'work': [], 'evidence': []})
        self.assertEqual(task['id'], 'FND-001')
        self.assertTrue(task['source_ids'])

    def test_already_studied_task_does_not_starve_other_gaps(self):
        task = client.choose_foundation_task(foundation, questions, {'work': [], 'evidence': [{'task_id': 'FND-001'}]})
        self.assertEqual(task['id'], 'FND-002')

    def test_owner_target_focus_is_preserved(self):
        task = client.choose_foundation_task(foundation, questions, {'work': [], 'evidence': []}, 'MTS-060')
        self.assertEqual(task['id'], 'FND-003')
        self.assertEqual(task['source_ids'], ['REF-006'])

    def test_development_continues_after_research_completion(self):
        completed = [{**q, 'status': 'verified'} for q in questions]
        task = client.choose_foundation_task(foundation, completed, {'work': [], 'evidence': []})
        self.assertTrue(task['id'].startswith('DEV-'))

    def test_no_fake_work_after_development_completion(self):
        completed = [{**q, 'status': 'verified'} for q in questions]
        self.assertIsNone(client.choose_foundation_task(foundation, completed, {'work': [], 'evidence': [], 'development': {'development_complete': True}}))


if __name__ == '__main__':
    unittest.main()
