import copy
import json
import unittest
from pathlib import Path
from importlib.util import spec_from_file_location, module_from_spec

root = Path(__file__).resolve().parents[1]
static = root / 'dist' if (root / 'dist' / 'data').is_dir() else root


def module(name, filename):
    spec = spec_from_file_location(name, root / 'tools' / filename)
    value = module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


validator = module('validator', 'validate-research.py')
prediction = module('prediction', 'run-prediction.py')
schema = json.loads((static / 'data' / 'research-tools.json').read_text(encoding='utf-8'))


class ResearchTests(unittest.TestCase):
    def record(self, kind):
        spec = next(s for s in schema['types'] if s['id'] == kind)
        r = {'schema_version': 1, 'type': kind, 'endpoint_id': schema['endpoint_id'], 'review_status': 'submitted'}
        for field in spec['fields']:
            name, kind = field['name'], field['type']
            r[name] = 1 if kind == 'number' else ['https://example.org/evidence'] if kind == 'urls' else 'https://example.org/evidence' if kind == 'url' else 'a' * 64 if kind == 'sha256' else field['options'][0] if kind == 'select' else 'Completed proposal text'
        r['record_id'] = 'TEST-RECORD-001'
        return r

    def test_mapping_unknown_denominator_allowed(self):
        r = self.record('mapping')
        r.update(region_id='LH-TEMPORAL', observed_count=20, denominator=None)
        self.assertEqual(validator.validate(r, schema, {'LH-TEMPORAL'}), [])

    def test_mapping_cannot_exceed_denominator(self):
        r = self.record('mapping')
        r.update(region_id='LH-TEMPORAL', observed_count=20, denominator=10)
        self.assertTrue(any('denominator' in e for e in validator.validate(r, schema, {'LH-TEMPORAL'})))

    def test_non_finite_and_unknown_regions_rejected(self):
        r = self.record('mapping')
        r.update(region_id='IMAGINARY', observed_count=float('nan'))
        errors = validator.validate(r, schema, {'LH-TEMPORAL'})
        self.assertTrue(any('finite' in e for e in errors))
        self.assertTrue(any('region_id' in e for e in errors))

    def test_self_review_and_self_acceptance_rejected(self):
        r = self.record('review')
        r.update(author='same-author', subject_author='same-author', review_status='accepted')
        errors = validator.validate(r, schema)
        self.assertTrue(any('own independent review' in e for e in errors))
        self.assertTrue(any('submitted' in e for e in errors))

    def test_partner_claim_requires_evidence(self):
        r = self.record('dossier')
        r.update(partner_status='documented_commitment', partner_evidence_url=None)
        self.assertTrue(any('partner commitment' in e for e in validator.validate(r, schema)))

    def test_prediction_leakage_rejected(self):
        rows, weights = prediction.demo()
        with self.assertRaisesRegex(ValueError, 'disjoint'):
            prediction.evaluate(rows, weights, ['s0'], ['s0'])

    def test_prediction_sampling_mismatch_rejected(self):
        rows, weights = prediction.demo()
        rows[5]['time'] += 0.1
        with self.assertRaisesRegex(ValueError, 'regular sampling'):
            prediction.evaluate(rows, weights, ['s0'], ['s1'])

    def test_deterministic_demo_and_controls(self):
        rows, weights = prediction.demo()
        args = (rows, weights, ['s0', 's1', 's2', 's3'], ['s4', 's5', 's6', 's7'])
        result = prediction.evaluate(*args)
        self.assertEqual(result, prediction.evaluate(*args))
        metrics = result['metrics']
        self.assertLess(metrics['connectome_constrained']['one_step_mse'], metrics['autoregressive_baseline']['one_step_mse'])
        self.assertLess(metrics['connectome_constrained']['one_step_mse'], metrics['permuted_connectome']['one_step_mse'])

    def test_published_demo_matches_runner(self):
        published = json.loads((static / 'data' / 'prediction-demo.json').read_text(encoding='utf-8'))
        self.assertEqual(published['result_kind'], 'synthetic_software_demonstration')
        self.assertEqual(published['species'], 'synthetic')
        rows, weights = prediction.demo()
        result = prediction.evaluate(rows, weights, published['split']['train_sessions'], published['split']['test_sessions'])
        for name, metric in result['metrics'].items():
            self.assertAlmostEqual(metric['one_step_mse'], published['metrics'][name]['one_step_mse'], places=12)


if __name__ == '__main__':
    unittest.main()
