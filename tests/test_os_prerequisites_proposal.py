"""Hermetic contracts: OS prerequisites proposal for ansible-workstation."""
from __future__ import annotations

import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from probe_loader import SCRIPTS, load_probe

module = load_probe("propose-os-prerequisites.py")
COMMANDS = {row[1] for row in module.MATRIX}


class OsPrerequisitesProposal(unittest.TestCase):
    def test_matrix_covers_the_four_required_families(self):
        self.assertLessEqual({"pcscd", "fido2-token", "pkcs11-tool", "ykman"}, COMMANDS)

    def test_all_rows_complete_and_unique(self):
        self.assertEqual(len(COMMANDS), len(module.MATRIX))
        for row in module.MATRIX:
            self.assertEqual(len(row), 4)
            self.assertTrue(all(isinstance(cell, str) and cell for cell in row))

    def test_only_path_lookup_never_runs_or_installs(self):
        with patch.object(module.shutil, "which", return_value=None) as which, \
             patch("subprocess.run") as run, patch("subprocess.Popen") as popen:
            report = module.snapshot()
        run.assert_not_called()
        popen.assert_not_called()
        self.assertEqual(which.call_count, len(module.MATRIX))
        self.assertEqual(len(report["missing"]), len(module.MATRIX))
        self.assertFalse(report["installs_anything"])
        self.assertFalse(report["versions_pinned"])
        self.assertFalse(report["hardware_mutation_authorized"])
        self.assertEqual(report["status"], "NO-GO")

    def test_found_is_never_a_proof(self):
        with patch.object(module.shutil, "which", return_value="/usr/bin/x"):
            report = module.snapshot()
        self.assertEqual({row["on_path"] for row in report["matrix"]}, {"FOUND_UNVERIFIED"})
        self.assertEqual(report["missing"], [])

    def test_source_has_no_installer_or_privilege(self):
        code = (SCRIPTS / "propose-os-prerequisites.py").read_text()
        executable = "\n".join(line for line in code.splitlines()
                               if not line.lstrip().startswith(("#", '"')))
        for forbidden in ("apt-get", "apt install", "sudo", "pip install", "subprocess", "os.system"):
            self.assertNotIn(forbidden, executable)

    def test_commands_are_used_by_existing_probes(self):
        corpus = "".join(p.read_text() for p in SCRIPTS.iterdir()
                         if p.suffix in (".sh", ".py") and p.name != "propose-os-prerequisites.py")
        for command in COMMANDS - {"pkcs11-tool", "fido2-token", "age"}:
            self.assertIn(command, corpus)

    def test_json_output_and_arguments_rejected(self):
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(module.main([]), 0)
        self.assertEqual(json.loads(out.getvalue())["owner"], "ansible-workstation")
        with redirect_stderr(io.StringIO()):
            self.assertEqual(module.main(["--install"]), 2)


if __name__ == "__main__":
    unittest.main()
