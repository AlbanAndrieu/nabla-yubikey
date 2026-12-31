"""Contrat hors ligne de la politique de confiance PKI (roadmap-vault-pki, P1)."""
from __future__ import annotations

import importlib.util
import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "scripts/workstation/validate-pki-trust-policy.py"
spec = importlib.util.spec_from_file_location("pki_trust", SOURCE)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

OK = {name: True for name in m.BOOLEANS} | {
    "schema": m.SCHEMA, "eku": ["clientAuth"], "root_ttl_days": 3650,
    "intermediate_ttl_days": 1825, "leaf_ttl_days": 365, "crl_next_update_hours": 24}


class PkiTrustPolicy(unittest.TestCase):
    def test_root_design_preserves_single_intermediate_and_rollback(self):
        adr = (SOURCE.parents[2] / "docs/adr/adr-vault-pki-trust-20261214.md").read_text()
        for marker in ("pathlen:1", "pathlen:0", "keyCertSign", "cRLSign",
                       "ancienne CA expirée", "aucune activation automatique"):
            with self.subTest(marker=marker):
                self.assertIn(marker, adr)

    def test_valid(self):
        self.assertEqual(m.evaluate(OK), "OK")

    def test_extra_or_missing_key_refused(self):
        self.assertEqual(m.evaluate(OK | {"url": "https://x"}), "UNEXPECTED_OR_MISSING_KEYS")
        self.assertEqual(m.evaluate({k: v for k, v in OK.items() if k != "eku"}),
                         "UNEXPECTED_OR_MISSING_KEYS")
        self.assertEqual(m.evaluate([]), "UNEXPECTED_OR_MISSING_KEYS")

    def test_every_requirement_is_mandatory(self):
        for name in m.BOOLEANS:
            with self.subTest(name=name):
                self.assertEqual(m.evaluate(OK | {name: False}), f"REQUIREMENT_FALSE:{name}")
                self.assertEqual(m.evaluate(OK | {name: 1}), f"NOT_BOOLEAN:{name}")

    def test_eku(self):
        self.assertEqual(m.evaluate(OK | {"eku": ["serverAuth", "clientAuth"]}), "EKU_NOT_ALLOWED")
        self.assertEqual(m.evaluate(OK | {"eku": ["anyExtendedKeyUsage"]}), "EKU_CLIENTAUTH_MISSING")
        self.assertEqual(m.evaluate(OK | {"eku": ["emailProtection"]}), "EKU_CLIENTAUTH_MISSING")
        self.assertEqual(m.evaluate(OK | {"eku": []}), "BAD_EKU")
        self.assertEqual(m.evaluate(OK | {"eku": ["clientAuth", "clientAuth"]}), "BAD_EKU")

    def test_eku_structured_values_refused(self):
        for value in (["clientAuth", {}], ["clientAuth", []], ["clientAuth", 1], [None], [True]):
            with self.subTest(value=value):
                self.assertEqual(m.evaluate(OK | {"eku": value}), "BAD_EKU")

    def test_duplicate_json_fields_refused(self):
        # Each override is a public PKI declaration field, not a credential.
        # Test both conflicting and identical duplicates (last-wins JSON parsers
        # would silently accept them).
        conflicting_fields = {
            "audit_enabled": False,
            "leaf_ttl_days": 999,
            "eku": ["serverAuth"],
            "schema": "other",
        }
        for overrides in (conflicting_fields, OK):
            for name, value in overrides.items():
                with self.subTest(name=name, identical=value == OK[name]):
                    duplicate = json.dumps({name: value})[:-1]
                    content = duplicate + "," + json.dumps(OK)[1:]
                    self.assertEqual(self.run_cli(content),
                                     (1, "PKI_TRUST_POLICY_REFUSED:UNREADABLE"))

    def test_ttl_and_crl_bounds(self):
        self.assertEqual(m.evaluate(OK | {"leaf_ttl_days": 1825}), "TTL_ORDER")
        self.assertEqual(m.evaluate(OK | {"root_ttl_days": 1000}), "TTL_ORDER")
        self.assertEqual(m.evaluate(OK | {"leaf_ttl_days": 399, "intermediate_ttl_days": 2000}),
                         "LEAF_TTL_TOO_LONG")
        self.assertEqual(m.evaluate(OK | {"crl_next_update_hours": 169}), "CRL_TOO_STALE")
        self.assertEqual(m.evaluate(OK | {"leaf_ttl_days": 0}), "NOT_POSITIVE_INT:leaf_ttl_days")
        self.assertEqual(m.evaluate(OK | {"leaf_ttl_days": True}), "NOT_POSITIVE_INT:leaf_ttl_days")

    def run_cli(self, content):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "p.json"
            p.write_text(content, encoding="utf-8")
            out = io.StringIO()
            with redirect_stdout(out):
                code = m.main(["x", str(p)])
            return code, out.getvalue().strip()

    def test_cli(self):
        self.assertEqual(self.run_cli(json.dumps(OK)), (0, "PKI_TRUST_POLICY_OK"))
        self.assertEqual(self.run_cli("{")[1], "PKI_TRUST_POLICY_REFUSED:UNREADABLE")
        self.assertEqual(self.run_cli(" " * 3000)[1], "PKI_TRUST_POLICY_REFUSED:TOO_LARGE")
        code, line = self.run_cli(json.dumps(OK | {"audit_enabled": False}))
        self.assertEqual((code, line), (1, "PKI_TRUST_POLICY_REFUSED:REQUIREMENT_FALSE:audit_enabled"))


if __name__ == "__main__":
    unittest.main()
