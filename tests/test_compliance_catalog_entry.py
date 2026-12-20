"""Contrat hors ligne de l'entrée de catalogue de conformité (sans identité de carte)."""
from __future__ import annotations

import datetime as dt
import importlib.util
import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

SOURCE = (Path(__file__).resolve().parents[1] /
          "scripts/workstation/build-compliance-catalog-entry.py")
spec = importlib.util.spec_from_file_location("compliance_entry", SOURCE)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

TODAY = dt.date(2026, 12, 14)
OK = {name: True for name in m.BOOLEANS} | {
    "schema": m.SCHEMA, "form_factor": "usb-c-nfc",
    "firmware_major": 5, "checked_on": "2026-12-01"}


class ComplianceEntry(unittest.TestCase):
    def reason(self, data):
        return m.build(data, TODAY)[0]

    def test_valid_input_builds_entry(self):
        reason, entry = m.build(OK, TODAY)
        self.assertEqual(reason, "OK")
        self.assertEqual(entry["source"], "owner-declared")
        self.assertEqual(set(entry), set(m.KEYS) | {"source"})

    def test_identity_like_keys_refused(self):
        for key in ("serial", "fingerprint", "path", "passphrase", "url"):
            with self.subTest(key=key):
                self.assertEqual(self.reason(OK | {key: "12345678"}),
                                 "UNEXPECTED_OR_MISSING_KEYS")
        self.assertEqual(self.reason({k: v for k, v in OK.items() if k != "checked_on"}),
                         "UNEXPECTED_OR_MISSING_KEYS")

    def test_free_text_form_factor_refused(self):
        self.assertEqual(self.reason(OK | {"form_factor": "12345678"}),
                         "FORM_FACTOR_NOT_ALLOWED")

    def test_types_and_ranges(self):
        self.assertTrue(self.reason(OK | {"fido2_pin_set": 1}).startswith("NOT_BOOLEAN"))
        for bad in (True, "5", 0, 10, 5.0):
            with self.subTest(bad=bad):
                self.assertEqual(self.reason(OK | {"firmware_major": bad}),
                                 "FIRMWARE_MAJOR_INVALID")
        self.assertEqual(self.reason(OK | {"schema": "v2"}), "SCHEMA_VERSION_UNSUPPORTED")
        self.assertEqual(self.reason([OK]), "SCHEMA_INVALID")

    def test_dates(self):
        self.assertEqual(self.reason(OK | {"checked_on": "hier"}), "DATE_INVALID")
        self.assertEqual(self.reason(OK | {"checked_on": "2027-01-01"}), "DATE_IN_FUTURE")
        self.assertEqual(self.reason(OK | {"checked_on": "2025-01-01"}), "ATTESTATION_STALE")

    def test_structured_form_factor_refused_without_exception(self):
        for value in ([], {}, ["usb-c"]):
            with self.subTest(value=value):
                self.assertEqual(self.reason(OK | {"form_factor": value}),
                                 "FORM_FACTOR_NOT_ALLOWED")

    def test_date_requires_calendar_string(self):
        for value in (20261201, "20261201", "2026-W49-2"):
            with self.subTest(value=value):
                self.assertEqual(self.reason(OK | {"checked_on": value}), "DATE_INVALID")

    def test_duplicate_field_refused_without_echo(self):
        raw = json.dumps(OK).replace('"fido2_pin_set": true',
                                    '"fido2_pin_set": false, "fido2_pin_set": true')
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "duplicate.json"
            path.write_text(raw)
            output = io.StringIO()
            with redirect_stdout(output):
                code = m.main([str(path)], TODAY)
            self.assertEqual(code, 1)
            self.assertEqual(output.getvalue().strip(),
                             "COMPLIANCE_ENTRY_REFUSED:INPUT_UNREADABLE")

    def test_main_exit_codes_and_no_identity_in_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            good = Path(tmp) / "a.json"
            good.write_text(json.dumps(OK))
            bad = Path(tmp) / "b.json"
            bad.write_text(json.dumps(OK | {"serial": "12345678"}))
            link = Path(tmp) / "l.json"
            link.symlink_to(good)
            out = io.StringIO()
            with redirect_stdout(out):
                self.assertEqual(m.main([str(good)], TODAY), 0)
            lines = out.getvalue().splitlines()
            self.assertEqual(lines[0], "COMPLIANCE_ENTRY_OK")
            self.assertNotIn("serial", lines[1])
            for p, code in ((bad, 1), (link, 1), (Path(tmp) / "none.json", 1)):
                with self.subTest(p=p.name), redirect_stdout(io.StringIO()) as o:
                    self.assertEqual(m.main([str(p)], TODAY), code)
                    self.assertIn("COMPLIANCE_ENTRY_REFUSED", o.getvalue())
                    self.assertNotIn("12345678", o.getvalue())
            with redirect_stdout(io.StringIO()):
                self.assertEqual(m.main([], TODAY), 2)


if __name__ == "__main__":
    unittest.main()
