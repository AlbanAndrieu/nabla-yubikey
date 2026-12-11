"""Contrat hermétique du diagnostic pass : aucun appel réel à GnuPG."""
from __future__ import annotations

import importlib.util
import io
import json
import subprocess
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

SOURCE = Path(__file__).resolve().parents[1] / "scripts/workstation/inspect-pass-gpg-key-readonly.py"
spec = importlib.util.spec_from_file_location("pass_gpg_key_probe", SOURCE)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

SEC = "sec:u:4096:1:AAAA:1700000000:::u:::scESC:::+:::23::0:\n"
SOFT = "ssb:u:4096:1:BBBB:1700000000::::::e:::+:::23:\n"
CARD = "ssb:u:4096:1:BBBB:1700000000::::::e:::D2760001240100000006123456780000:::23:\n"
STUB = "ssb:u:4096:1:BBBB:1700000000::::::e:::#:::23:\n"
EXPIRED = "ssb:e:4096:1:CCCC:1700000000:1700000001:::::e:::+:::23:\n"
SIGN_ONLY = "ssb:u:4096:1:DDDD:1700000000::::::s:::+:::23:\n"


class PassKeyClassification(unittest.TestCase):
    def test_states(self):
        cases = {
            SEC + SOFT: ("SOFTWARE_ONLY", 0, 1),
            SEC + CARD: ("ON_CARD_ONLY", 1, 0),
            SEC + STUB: ("UNKNOWN", 0, 0),
            SEC + CARD + STUB: ("UNKNOWN", 1, 0),
            SEC + CARD + SEC: ("UNKNOWN", 1, 0),
            SEC + SOFT.replace(":+:", "::"): ("UNKNOWN", 0, 0),
            SEC + SOFT + CARD: ("ON_CARD_AND_SOFTWARE_COPY", 1, 1),
            SEC + EXPIRED + SIGN_ONLY: ("NO_ENCRYPTION_SUBKEY", 0, 0),
            "": ("NO_ENCRYPTION_SUBKEY", 0, 0),
        }
        for text, (state, card, soft) in cases.items():
            with self.subTest(text=text):
                self.assertEqual(mod.classify(text),
                                 {"state": state, "card_stubs": card, "software_subkeys": soft,
                                  "unknown_subkeys": int(text in (SEC + STUB, SEC + CARD + STUB, SEC + SOFT.replace(":+:", "::")))})

    def test_unusable_primary_key_is_never_on_card_only(self):
        for state in ("r", "e", "d", "i"):
            with self.subTest(state=state):
                sec = SEC.replace("sec:u:", f"sec:{state}:")
                result = mod.classify(sec + CARD)
                self.assertEqual(result["state"], "UNKNOWN")
                self.assertEqual(result["unknown_subkeys"], 1)

    def test_probe_uses_listing_only_and_never_a_flag_like_id(self):
        fake = subprocess.CompletedProcess([], 0, SEC + CARD, "")
        with patch.object(mod.shutil, "which", return_value="/usr/bin/gpg"), \
             patch.object(mod.subprocess, "run", return_value=fake) as run:
            self.assertEqual(mod.probe("ABCD")["state"], "ON_CARD_ONLY")
            self.assertEqual(run.call_args.args[0], [
                "gpg", "--batch", "--no-tty", "--no-autostart", "--with-colons", "--list-secret-keys", "ABCD"])
            self.assertEqual(run.call_args.kwargs["stdin"], subprocess.DEVNULL)
            run.reset_mock()
            self.assertEqual(mod.probe("--export-secret-keys")["state"], "UNKNOWN")
            self.assertEqual(mod.probe(None)["state"], "UNKNOWN")
            run.assert_not_called()

    def test_missing_tool_error_and_timeout_are_not_success(self):
        with patch.object(mod.shutil, "which", return_value=None):
            self.assertEqual(mod.probe("ABCD")["state"], "TOOL_MISSING")
        bad = subprocess.CompletedProcess([], 2, SEC + CARD, "")
        with patch.object(mod.shutil, "which", return_value="/usr/bin/gpg"):
            with patch.object(mod.subprocess, "run", return_value=bad):
                self.assertEqual(mod.probe("ABCD")["state"], "UNKNOWN")
            with patch.object(mod.subprocess, "run",
                              side_effect=subprocess.TimeoutExpired("gpg", 10)):
                self.assertEqual(mod.probe("ABCD")["state"], "UNKNOWN")

    def test_output_never_leaks_id_or_serial_and_stays_no_go(self):
        with patch.object(mod, "key_id", return_value="ABCD"), \
             patch.object(mod.shutil, "which", return_value="/usr/bin/gpg"), \
             patch.object(mod.subprocess, "run",
                          return_value=subprocess.CompletedProcess([], 0, SEC + CARD, "")), \
             patch.object(mod.sys, "argv", ["x"]):
            buf = io.StringIO()
            with redirect_stdout(buf):
                code = mod.main()
        self.assertEqual(code, 0)
        data = json.loads(buf.getvalue())
        self.assertEqual(data["status"], "NO-GO")
        self.assertFalse(data["two_cards_verified"])
        self.assertNotIn("D2760001", buf.getvalue())
        self.assertNotIn("ABCD", buf.getvalue())

    def test_software_key_exits_3(self):
        with patch.object(mod, "key_id", return_value="ABCD"), \
             patch.object(mod.shutil, "which", return_value="/usr/bin/gpg"), \
             patch.object(mod.subprocess, "run",
                          return_value=subprocess.CompletedProcess([], 0, SEC + SOFT, "")), \
             patch.object(mod.sys, "argv", ["x"]), redirect_stdout(io.StringIO()):
            self.assertEqual(mod.main(), 3)


class KeyIdAndExitCodes(unittest.TestCase):
    def _id_file(self, text):
        import tempfile
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        path = Path(d.name) / ".gpg-id"
        if text is not None:
            path.write_text(text)
        return path

    def test_key_id_env_wins_then_file_skips_blanks_and_comments(self):
        path = self._id_file("\n# clé principale\n  ABCD  \n")
        with patch.object(mod, "ID_FILE", path):
            with patch.dict(mod.os.environ, {"PASS_GPG_ID": " ENVID "}, clear=True):
                self.assertEqual(mod.key_id(), "ENVID")
            with patch.dict(mod.os.environ, {"PASS_GPG_ID": ""}, clear=True):
                self.assertEqual(mod.key_id(), "ABCD")

    def test_configuration_pass_personnalisee_non_resolue(self):
        path = self._id_file("ABCD\n")
        for variable in ("PASSWORD_STORE_DIR", "PASSWORD_STORE_GPG_KEY"):
            with self.subTest(variable=variable), patch.object(mod, "ID_FILE", path), \
                 patch.dict(mod.os.environ, {"PASS_GPG_ID": "", variable: "custom"}, clear=True):
                self.assertIsNone(mod.key_id())

    def test_key_id_missing_or_empty_file_is_none(self):
        for text in (None, "", "\n# commentaire seul\n", "ABCD\nEFGH\n"):
            with self.subTest(text=text), \
                 patch.object(mod, "ID_FILE", self._id_file(text)), \
                 patch.dict(mod.os.environ, {"PASS_GPG_ID": ""}, clear=True):
                self.assertIsNone(mod.key_id())

    def test_oversized_or_control_character_id_is_refused(self):
        for text in ("A" * 5000 + "\n", "AB\x00CD\n", "AB\x1b[31mCD\n"):
            with self.subTest(text=text[:8]), \
                 patch.object(mod, "ID_FILE", self._id_file(text)), \
                 patch.dict(mod.os.environ, {"PASS_GPG_ID": ""}, clear=True):
                self.assertIsNone(mod.key_id())
        with patch.dict(mod.os.environ, {"PASS_GPG_ID": "AB\x1bCD"}, clear=True):
            self.assertIsNone(mod.key_id())
        with patch.object(mod.shutil, "which", return_value="/usr/bin/gpg"), \
             patch.object(mod.subprocess, "run") as run:
            self.assertEqual(mod.probe("AB\nCD")["state"], "UNKNOWN")
            run.assert_not_called()

    def test_mixed_and_unknown_states_exit_3_and_arguments_exit_2(self):
        for text in (SEC + SOFT + CARD, SEC + STUB, SEC + CARD + STUB, ""):
            with self.subTest(text=text), \
                 patch.object(mod, "key_id", return_value="ABCD"), \
                 patch.object(mod.shutil, "which", return_value="/usr/bin/gpg"), \
                 patch.object(mod.subprocess, "run",
                              return_value=subprocess.CompletedProcess([], 0, text, "")), \
                 patch.object(mod.sys, "argv", ["x"]), redirect_stdout(io.StringIO()):
                self.assertEqual(mod.main(), 3)
        with patch.object(mod.sys, "argv", ["x", "--foo"]), \
             patch.object(mod.subprocess, "run") as run:
            self.assertEqual(mod.main(), 2)
            run.assert_not_called()


if __name__ == "__main__":
    unittest.main()
