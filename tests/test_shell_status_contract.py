"""Hermetic contract for the source-only scripts/workstation/shell-status.sh helper."""
import os
import subprocess
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "workstation" / "shell-status.sh"


def run_bash(body, **env):
    """Source the helper in a clean bash (stdout/stderr are pipes, never a TTY)."""
    base = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "TERM": "xterm"}
    base.update(env)
    return subprocess.run(["bash", "-c", f'source "{SCRIPT}"; {body}'],
                          capture_output=True, text=True, env=base, timeout=20)


class ShellStatusContract(unittest.TestCase):
    def test_syntax(self):
        subprocess.run(["bash", "-n", str(SCRIPT)], check=True)

    def test_import_is_silent(self):
        result = run_bash(":")
        self.assertEqual((result.returncode, result.stdout, result.stderr), (0, "", ""))

    def test_non_tty_uses_plain_markers_without_escape_codes(self):
        result = run_bash("nabla_status ok 'all good'; nabla_status info 'fyi'")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "[OK] all good\n[INFO] fyi\n")
        self.assertNotIn("\033", result.stdout)
        self.assertEqual(result.stderr, "")

    def test_warn_and_error_go_to_stderr(self):
        result = run_bash("nabla_status warn 'careful'; nabla_status error 'broken'")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertEqual(result.stderr, "[WARN] careful\n[ERROR] broken\n")

    def test_unknown_kind_is_refused_with_code_2(self):
        result = run_bash("nabla_status bogus 'x'")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("Unknown status type", result.stderr)

    def test_message_words_are_joined(self):
        result = run_bash("nabla_status ok one two  three")
        self.assertEqual(result.stdout, "[OK] one two three\n")

    def test_no_color_is_honoured_when_set(self):
        result = run_bash("nabla_status ok 'x'", NO_COLOR="1")
        self.assertEqual(result.stdout, "[OK] x\n")
        self.assertEqual(result.stdout.count("\033"), 0)


if __name__ == "__main__":
    unittest.main()
