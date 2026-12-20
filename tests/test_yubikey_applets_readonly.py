"""Hermetic contracts: read-only YubiKey applet inventory, no serial leak."""
from __future__ import annotations

import io
import json
import subprocess
import unittest
from contextlib import redirect_stdout
from types import SimpleNamespace
from unittest.mock import patch

from probe_loader import load_probe

module = load_probe("inspect-yubikey-applets-readonly.py")

LIST = "YubiKey 5 NFC (5.4.3) [OTP+FIDO+CCID] Serial: 12345678\n"
DEVICE = """Device type: YubiKey 5 NFC
Serial number: 12345678
Firmware version: 5.4.3
Form factor: Keychain (USB-A)

Applications\tUSB    \tNFC
Yubico OTP  \tEnabled\tEnabled
FIDO2       \tEnabled\tDisabled
PIV         \tEnabled\tEnabled
"""
FIDO = "AAGUID:             2fc0579f-8113-47ea-b116-bb5a8db9202a\nPIN:                8 attempt(s) remaining\n"
OPENPGP = "PIN tries remaining:        3\nReset code tries remaining: 0\nAdmin PIN tries remaining:  3\nKDF enabled:                False\n"
PIV = """PIN tries remaining:      3/3
PUK tries remaining:      3/3
Management key is stored on the YubiKey, protected by PIN.
Slot 9A (AUTHENTICATION):
  Subject DN:       CN=private-name
"""
OTP = "Slot 1: programmed\nSlot 2: empty\n"
OUTPUTS = {"list": LIST, "serials": "12345678\n", "info": DEVICE, "fido": FIDO, "openpgp": OPENPGP,
           "piv": PIV, "otp": OTP}


def fake_run(outputs):
    def run(command, **kwargs):
        value = outputs["serials" if command[1:] == ["list", "--serials"] else command[1]]
        if value is None:
            return SimpleNamespace(returncode=1, stdout="")
        return SimpleNamespace(returncode=0, stdout=value)
    return run


def snapshot_with(**overrides):
    with patch("shutil.which", return_value="/usr/bin/ykman"), \
         patch("subprocess.run", side_effect=fake_run({**OUTPUTS, **overrides})):
        return module.snapshot()


class AppletContracts(unittest.TestCase):
    def test_ykman_is_read_only_and_never_prompts(self):
        with patch("shutil.which", return_value="/usr/bin/ykman"), \
             patch("subprocess.run", side_effect=fake_run(OUTPUTS)) as run:
            module.snapshot()
        commands = [call.args[0] for call in run.call_args_list]
        self.assertEqual(commands, [["ykman", "list"], ["ykman", "list", "--serials"], ["ykman", "info"],
                                    ["ykman", "fido", "info"], ["ykman", "openpgp", "info"],
                                    ["ykman", "piv", "info"], ["ykman", "otp", "info"]])
        for call in run.call_args_list:
            self.assertEqual(call.kwargs["stdin"], subprocess.DEVNULL)

    def test_report_names_the_plugged_key_role(self):
        with patch.dict("os.environ", {"YUBIKEY_ROLES": "5678=principale"}):
            report = snapshot_with()
        self.assertEqual(report["role"], "principale")
        self.assertEqual(report["otp"], {"slot1": True, "slot2": False})

    def test_unreadable_section_never_hides_other_findings(self):
        report = snapshot_with(fido=None, piv=PIV + "WARNING: Using default PIN!\n")
        self.assertIn("FIDO_UNREADABLE", report["blocking"])
        self.assertIn("PIV_DEFAULT_CREDENTIALS", report["blocking"])
        self.assertNotIn("FIDO2_PIN_NOT_SET", report["blocking"])

    def test_unrecognized_otp_output_is_unreadable_not_empty(self):
        report = snapshot_with(otp="Device busy\n")
        self.assertIsNone(report["otp"])
        self.assertIn("OTP_UNREADABLE", report["blocking"])

    def test_go_report_never_leaks_serial_subject_or_aaguid(self):
        out = io.StringIO()
        with patch("shutil.which", return_value="/usr/bin/ykman"), \
             patch("subprocess.run", side_effect=fake_run(OUTPUTS)), redirect_stdout(out):
            self.assertEqual(module.main([]), 0)
        report = json.loads(out.getvalue())
        self.assertEqual(report["status"], "GO")
        self.assertEqual(report["piv"]["slots"], ["9A"])
        self.assertEqual(report["fido"]["pin_attempts"], 8)
        self.assertEqual(report["device"]["applications"]["FIDO2"], {"usb": True, "nfc": False})
        self.assertEqual(sorted(report["advice"]), ["NFC_ENABLED", "OPENPGP_KDF_DISABLED", "OTP_USB_ENABLED"])
        for leaked in ("12345678", "private-name", "2fc0579f"):
            self.assertNotIn(leaked, out.getvalue())

    def test_device_count_must_be_one(self):
        for raw in ("", LIST * 2, None):
            report = snapshot_with(list=raw)
            self.assertEqual(report["status"], "NO-GO")
            self.assertEqual(report["blocking"], ["DEVICE_COUNT_NOT_ONE"])
            self.assertNotIn("fido", report)

    def test_blocking_findings(self):
        cases = {
            "FIDO2_PIN_NOT_SET": {"fido": "PIN:                Not set\n"},
            "FIDO2_PIN_ALMOST_BLOCKED": {"fido": "PIN:                1 attempt(s) remaining\n"},
            "OPENPGP_ADMIN_PIN_ALMOST_BLOCKED": {"openpgp": OPENPGP.replace("Admin PIN tries remaining:  3",
                                                                            "Admin PIN tries remaining:  0")},
            "PIV_DEFAULT_CREDENTIALS": {"piv": PIV + "WARNING: Using default PIN!\n"},
            "PIV_UNREADABLE": {"piv": None},
        }
        for finding, override in cases.items():
            report = snapshot_with(**override)
            self.assertEqual(report["status"], "NO-GO", finding)
            self.assertIn(finding, report["blocking"])

    def test_truncated_fido_piv_openpgp_or_device_never_reports_go(self):
        for field, raw in (("fido", "PIN: unavailable\n"),
                           ("piv", "PIN tries remaining: 3/3\n"),
                           ("openpgp", "Admin PIN tries remaining: 3\n"),
                           ("info", "Firmware version: 5.4.3\n")):
            report = snapshot_with(**{field: raw})
            expected = {"fido": "FIDO_UNREADABLE", "piv": "PIV_UNREADABLE",
                        "openpgp": "OPENPGP_UNREADABLE", "info": "DEVICE_UNREADABLE"}[field]
            self.assertEqual(report["status"], "NO-GO", field)
            self.assertIn(expected, report["blocking"], field)

    def test_otp_duplicate_or_conflicting_rows_are_unknown(self):
        for raw in ("Slot 1: programmed\nSlot 1: empty\nSlot 2: programmed\n",
                    "Slot 1: programmed\nSlot 1: programmed\nSlot 2: programmed\n"):
            self.assertIsNone(module.parse_otp(raw))
            self.assertIn("OTP_UNREADABLE", snapshot_with(otp=raw)["blocking"])

    def test_refuse_mutating_ykman_commands_without_spawning_a_process(self):
        with patch("shutil.which", return_value="/usr/bin/ykman"), \
             patch("subprocess.run") as runner:
            for args in (["piv", "reset"], ["fido", "reset"],
                         ["otp", "chalresp", "2"], ["config", "usb", "--disable", "OTP"]):
                self.assertIsNone(module.ykman(args))
            runner.assert_not_called()

    def test_duplicate_counters_and_pin_conflicts_fail_closed(self):
        samples = (
            ("fido", FIDO + "PIN: 0 attempt(s) remaining\n", "FIDO_UNREADABLE"),
            ("fido", FIDO + "PIN: Not set\n", "FIDO_UNREADABLE"),
            ("openpgp", OPENPGP + "KDF enabled: True\n", "OPENPGP_UNREADABLE"),
            ("openpgp", OPENPGP + "PIN tries remaining: 0\n", "OPENPGP_UNREADABLE"),
            ("piv", PIV + "PUK tries remaining: 0/3\n", "PIV_UNREADABLE"),
        )
        for section, raw, code in samples:
            with self.subTest(section=section, finding=code):
                report = snapshot_with(**{section: raw})
                self.assertEqual(report["status"], "NO-GO")
                self.assertIn(code, report["blocking"])

    def test_malformed_retry_counters_never_report_go(self):
        samples = (
            ("openpgp", OPENPGP.replace("3\n", "3invalid\n", 1), "OPENPGP_UNREADABLE"),
            ("openpgp", OPENPGP.replace("Admin PIN tries remaining:  3",
                                        "Admin PIN tries remaining:  3/unknown"),
             "OPENPGP_UNREADABLE"),
            ("openpgp", OPENPGP + "PIN tries remaining: unavailable\n", "OPENPGP_UNREADABLE"),
            ("openpgp", OPENPGP + "Admin PIN tries remaining: unavailable\n", "OPENPGP_UNREADABLE"),
            ("piv", PIV + "PIN tries remaining: unavailable\n", "PIV_UNREADABLE"),
            ("piv", PIV + "PUK tries remaining: unavailable\n", "PIV_UNREADABLE"),
        )
        for section, raw, code in samples:
            with self.subTest(section=section, raw=raw):
                report = snapshot_with(**{section: raw})
                self.assertEqual(report["status"], "NO-GO")
                self.assertIn(code, report["blocking"])
                self.assertIsNone(report[section])
                self.assertFalse(report["hardware_mutation_authorized"])

    def test_retry_counter_spacing_and_piv_formats_remain_supported(self):
        for piv in (PIV, PIV.replace("3/3", "3")):
            report = snapshot_with(openpgp=OPENPGP.replace("3\n", "3 \t\n"), piv=piv)
            self.assertEqual(report["status"], "GO")
            self.assertEqual(report["openpgp"]["pin_tries"], 3)
            self.assertEqual(report["piv"]["puk_tries"], 3)

    def test_unknown_or_conflicting_application_states_fail_closed(self):
        for raw in (DEVICE.replace("Enabled\tDisabled", "Enabled\tUnknown"),
                    DEVICE.replace("Enabled\tDisabled", "Enabled\tDisabled") + "FIDO2\tEnabled\tEnabled\n",
                    DEVICE.replace("FIDO2       \tEnabled\tDisabled", "FIDO2       \tEnabled")):
            with self.subTest(raw=raw[-50:]):
                report = snapshot_with(info=raw)
                self.assertEqual(report["status"], "NO-GO")
                self.assertIn("DEVICE_UNREADABLE", report["blocking"])

    def test_missing_ykman_fails_closed(self):
        with patch("shutil.which", return_value=None), \
             patch("subprocess.run") as run:
            self.assertEqual(module.snapshot()["status"], "NO-GO")
            run.assert_not_called()
        with patch("shutil.which", return_value="/usr/bin/ykman"), \
             patch("subprocess.run", side_effect=subprocess.TimeoutExpired(["ykman"], 15)):
            self.assertIsNone(module.ykman(["list"]))

    def test_arguments_rejected(self):
        with patch("sys.stderr", new=io.StringIO()):
            self.assertEqual(module.main(["--reset"]), 2)


if __name__ == "__main__":
    unittest.main()
