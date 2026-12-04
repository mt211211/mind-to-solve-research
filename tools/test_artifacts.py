import copy
import json
import unittest
from pathlib import Path
from importlib.util import spec_from_file_location, module_from_spec

root = Path(__file__).resolve().parents[1]
spec = spec_from_file_location('validator', root / 'tools' / 'validate-artifacts.py')
validator = module_from_spec(spec)
spec.loader.exec_module(validator)


class PacketTests(unittest.TestCase):
    def setUp(self):
        self.packet = json.loads((root / 'evidence-packets' / 'h01-source-audit.json').read_text(encoding='utf-8'))

    def test_submitted_artifact(self):
        self.assertEqual(validator.validate(self.packet, root), [])

    def test_tampered_hash(self):
        self.packet['outputs'][0]['sha256'] = '0' * 64
        self.assertTrue(any('checksum mismatch' in e for e in validator.validate(self.packet, root)))

    def test_path_escape(self):
        self.packet['outputs'][0]['path'] = '../outside.md'
        self.assertTrue(any('outside repository' in e for e in validator.validate(self.packet, root)))

    def test_self_acceptance_rejected(self):
        self.packet['review_status'] = 'verified'
        self.assertTrue(any('separate maintainer' in e for e in validator.validate(self.packet, root)))

    def test_empty_evidence_rejected(self):
        self.packet['sources'] = []
        self.packet['outputs'] = []
        self.assertEqual(len(validator.validate(self.packet, root)), 2)


if __name__ == '__main__':
    unittest.main()
