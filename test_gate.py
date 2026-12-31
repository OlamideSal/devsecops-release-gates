import json
import unittest
from pathlib import Path
from gate import violations

class GateTests(unittest.TestCase):
    def setUp(self):
        self.doc = json.loads(Path("deployment.json").read_text())
        self.pod = self.doc["spec"]["template"]["spec"]
        self.sec = self.pod["containers"][0]["securityContext"]

    def test_secure_sample(self):
        self.assertEqual(violations(self.doc), [])

    def test_privileged_container(self):
        self.sec["privileged"] = True
        self.assertTrue(violations(self.doc))

    def test_root_disabled(self):
        self.sec["runAsUser"] = 0
        self.assertTrue(violations(self.doc))

    def test_missing_resources(self):
        del self.pod["containers"][0]["resources"]
        self.assertTrue(violations(self.doc))

    def test_host_network(self):
        self.pod["hostNetwork"] = True
        self.assertTrue(violations(self.doc))

    def test_init_container(self):
        self.pod["initContainers"] = [{"name":"unsafe","securityContext":{"privileged":True}}]
        self.assertTrue(violations(self.doc))

    def test_wrong_kind(self):
        self.assertTrue(violations({"kind":"Pod"}))
