"""Inventaire PIV des slots 9A/9C/9D/9E et 82-95 : synthétique, sans matériel."""
from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/workstation/inspect-yubikey-piv-slots-readonly.py"
spec = importlib.util.spec_from_file_location("yubikey_piv_slots", SCRIPT)
mod = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = mod
spec.loader.exec_module(mod)

PIV_INFO = """PIV version: 5.4.3
Slot 9A (AUTHENTICATION):
  Private key type: ECCP256
  Subject DN: CN=Alice Secret
  Issuer DN: CN=Corp CA
  Serial: 123456
  Fingerprint: aabbcc
  Not before: 2025-01-01 00:00:00
  Not after: 2027-01-01 00:00:00
"""


class PivSlots(unittest.TestCase):
    serial = "11110002"

    def run_inventory(self, piv=PIV_INFO, keys=None):
        s = self.serial
        replies = {("list", "--serials"): (0, s + "\n"),
                   ("--device", s, "info"): (0, "Serial number: " + s + "\n"),
                   ("--device", s, "piv", "info"): (0, piv)}
        for slot in mod.SLOTS:
            replies[("--device", s, "piv", "keys", "info", slot)] = (
                1, "Error: No key stored in slot " + slot + " (RETIRED1).")
        replies.update(keys or {})
        calls = []

        def fake(_serial, *args):
            calls.append(args)
            return replies[args]

        with patch.object(mod, "query", side_effect=fake):
            result, code = mod.snapshot(s)
        return result, code, calls

    def test_slot_list_covers_required_slots(self):
        self.assertEqual(len(mod.SLOTS), 4 + 20)
        self.assertIn("82", mod.SLOTS)
        self.assertIn("95", mod.SLOTS)

    def test_three_classes_and_no_identity_leak(self):
        key9d = ("--device", self.serial, "piv", "keys", "info", "9d")
        result, code, _ = self.run_inventory(keys={key9d: (0, "Key type: RSA2048\n")})
        self.assertEqual(code, 0)
        slots = result["slots"]
        self.assertEqual(slots["9A"], {"state": "CERT_PRESENT", "not_after": "2027-01-01",
                                       "key_type": "ECCP256"})
        self.assertEqual(slots["9D"]["state"], "KEY_POSSIBLE")
        self.assertEqual(slots["82"]["state"], "EMPTY_CONFIRMED")
        dump = json.dumps(result)
        for secret in ("Alice", "Corp CA", "123456", "aabbcc"):
            self.assertNotIn(secret, dump)
        self.assertFalse(result["hardware_mutation_authorized"])

    def test_unreadable_slot_is_unknown_and_fails_closed(self):
        key = ("--device", self.serial, "piv", "keys", "info", "90")
        result, code, _ = self.run_inventory(keys={key: (2, "PCSC timeout")})
        self.assertEqual(code, 3)
        self.assertEqual(result["slots"]["90"]["state"], "UNKNOWN")
        self.assertEqual(result["reason"], "PARTIAL_SLOT_INVENTORY")

    def test_wrong_identity_stops_before_piv(self):
        result, code, calls = self.run_inventory()
        self.assertEqual(code, 0)
        with patch.object(mod, "query", return_value=(0, "11110001\n")) as q:
            result, code = mod.snapshot(self.serial)
        self.assertEqual(code, 3)
        self.assertEqual(q.call_count, 1)

    def test_only_read_commands_allowed(self):
        for args in (("--device", self.serial, "piv", "keys", "generate", "82"),
                     ("--device", self.serial, "piv", "keys", "info", "96"),
                     ("--device", self.serial, "piv", "certificates", "export", "9a", "-")):
            with self.assertRaises(ValueError):
                mod.query(self.serial, *args)
        with self.assertRaises(ValueError):
            mod.query("00000000", "list", "--serials")

    def test_subprocess_closed_stdin(self):
        with patch.object(mod.subprocess, "run",
                          return_value=subprocess.CompletedProcess([], 0, "x\n", "")) as r:
            mod.query(self.serial, "--device", self.serial, "piv", "info")
        self.assertEqual(r.call_args.kwargs["stdin"], subprocess.DEVNULL)


if __name__ == "__main__":
    unittest.main()
