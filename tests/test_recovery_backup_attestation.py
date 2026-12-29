"""Contrat hors ligne de l'attestation de sauvegarde indépendante."""
from __future__ import annotations

import datetime as dt
import importlib.util
import io
import json
import os
from contextlib import redirect_stdout
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

SOURCE = (Path(__file__).resolve().parents[1] /
          "scripts/workstation/verify-recovery-backup-attestation.py")
spec = importlib.util.spec_from_file_location("recovery_attestation", SOURCE)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

TODAY = dt.date(2026, 12, 14)
OK = {name: True for name in m.BOOLEANS} | {"checked_on": "2026-12-01"}


class Attestation(unittest.TestCase):
    def verdict(self, data):
        return m.evaluate(data, TODAY)

    def test_complete_attestation_passes(self):
        self.assertEqual(self.verdict(OK), "RECOVERY_BACKUP_INDEPENDENT_ATTESTED")

    def test_each_false_boolean_fails_closed(self):
        for name in m.BOOLEANS:
            with self.subTest(name=name):
                self.assertEqual(self.verdict(OK | {name: False}),
                                 f"RECOVERY_BACKUP_NOT_INDEPENDENT:{name}=false")

    def test_truthy_non_boolean_refused(self):
        self.assertIn("NOT_BOOLEAN", self.verdict(OK | {"encrypted_copy_outside_nas": "yes"}))
        self.assertIn("NOT_BOOLEAN", self.verdict(OK | {"encrypted_copy_outside_nas": 1}))

    def test_extra_key_refused_so_no_secret_transits(self):
        self.assertIn("UNEXPECTED_OR_MISSING_KEYS", self.verdict(OK | {"passphrase": "x"}))
        self.assertIn("UNEXPECTED_OR_MISSING_KEYS",
                      self.verdict({k: v for k, v in OK.items() if k != "checked_on"}))

    def test_dates(self):
        self.assertIn("DATE_INVALID", self.verdict(OK | {"checked_on": "hier"}))
        self.assertIn("DATE_IN_FUTURE", self.verdict(OK | {"checked_on": "2027-01-01"}))
        self.assertIn("ATTESTATION_STALE", self.verdict(OK | {"checked_on": "2025-01-01"}))

    def test_date_requires_explicit_iso_calendar_string(self):
        for value in (20261201, "20261201", "2026-W49-2", None, True):
            with self.subTest(value=value):
                self.assertIn("DATE_INVALID", self.verdict(OK | {"checked_on": value}))

    def test_non_object_refused(self):
        self.assertIn("SCHEMA_INVALID", self.verdict([OK]))

    def test_main_exit_codes_and_unreadable_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            good = Path(tmp) / "a.json"
            good.write_text(json.dumps(OK))
            bad = Path(tmp) / "b.json"
            bad.write_text("{not json")
            link = Path(tmp) / "l.json"
            link.symlink_to(good)
            for path, code in ((good, 0), (bad, 1), (link, 1), (Path(tmp) / "none", 1)):
                with self.subTest(path=path.name), redirect_stdout(io.StringIO()):
                    self.assertEqual(m.main([str(path)], TODAY), code)
        with redirect_stdout(io.StringIO()):
            self.assertEqual(m.main([str(Path("/nonexistent")), "x"], TODAY), 2)

    def test_duplicate_boolean_cannot_hide_a_failed_attestation(self):
        # Le dernier true ne doit pas effacer une preuve false contradictoire.
        raw = json.dumps(OK).replace(
            '"encrypted_copy_outside_nas": true',
            '"encrypted_copy_outside_nas": false, "encrypted_copy_outside_nas": true',
        )
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "contradiction.json"
            path.write_text(raw)
            output = io.StringIO()
            with redirect_stdout(output):
                code = m.main([str(path)], TODAY)
            self.assertEqual(code, 1)
            self.assertIn("ATTESTATION_UNREADABLE", output.getvalue())

    def test_size_limit_survives_file_growth_after_stat(self):
        # Simule une taille périmée : la lecture elle-même doit rester bornée.
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "grown.json"
            path.write_text(json.dumps(OK) + " " * m.MAX_BYTES)
            metadata = list(path.stat())
            metadata[6] = 1
            output = io.StringIO()
            with patch.object(m.Path, "stat", return_value=os.stat_result(metadata)), \
                 redirect_stdout(output):
                code = m.main([str(path)], TODAY)
            self.assertEqual(code, 1)
            self.assertEqual(output.getvalue(),
                             "RECOVERY_BACKUP_NOT_INDEPENDENT:ATTESTATION_UNREADABLE\n")

    def test_source_has_no_hardware_or_network_calls(self):
        text = SOURCE.read_text(encoding="utf-8")
        for token in ("subprocess", "socket", "ykman", "gpg", "requests"):
            self.assertNotIn(token, text)


if __name__ == "__main__":
    unittest.main()
