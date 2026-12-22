"""Contrat hors ligne du runbook de reprise PKI (roadmap-vault-pki, P4)."""
from __future__ import annotations

import importlib.util
import io
from contextlib import redirect_stdout
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("pki_rb", ROOT / "scripts/workstation/verify-pki-recovery-runbook.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
RUNBOOK = ROOT / "docs/runbooks/pki-recovery-vault-yubikey.md"


class RecoveryRunbookTest(unittest.TestCase):
    def mutated(self, fn):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "rb.md"
            p.write_text(fn(RUNBOOK.read_text(encoding="utf-8")), encoding="utf-8")
            return m.check(p)

    def test_repo_runbook_ok(self):
        self.assertIsNone(m.check(RUNBOOK))

    def test_missing_scenario(self):
        self.assertIn("scénario absent", self.mutated(lambda t: t.replace("## Scénario : remplacement", "## Autre")))

    def test_exercise_must_be_declared(self):
        self.assertIn("exercice non déclaré", self.mutated(lambda t: t.replace("Exercice : NOT_RUN", "Fait", 1)))

    def test_ambiguous_exercise_status_refused(self):
        for status in ("NOT_DONE", "DONE_UNKNOWN", "NOT_RUN_EXTRA", "UNDONE"):
            with self.subTest(status=status):
                self.assertIn("exercice non déclaré", self.mutated(
                    lambda t: t.replace("Exercice : NOT_RUN", f"Exercice : {status}", 1)))

    def test_private_key_refused(self):
        self.assertEqual("clé privée", self.mutated(lambda t: t + "\n-----BEGIN " + "PRIVATE KEY-----\n"))

    def test_broken_link(self):
        self.assertIn("lien cassé", self.mutated(lambda t: t + "\n[x](absent-xyz.md)\n"))

    def test_main_exit_codes(self):
        with redirect_stdout(io.StringIO()):
            self.assertEqual(0, m.main(["x", str(RUNBOOK)]))
            self.assertEqual(1, m.main(["x", "/nonexistent.md"]))


if __name__ == "__main__":
    unittest.main()
