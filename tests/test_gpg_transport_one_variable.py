"""compare-gpg-card-transports.sh : une variable scdaemon à la fois, hors carte."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/workstation/compare-gpg-card-transports.sh"
FAKE_GPG = """#!/bin/sh
{ printf 'PROFILE %s\\n' "$(basename "$GNUPGHOME")"
  cat "$GNUPGHOME/scdaemon.conf"
  stat -c 'MODE %a' "$GNUPGHOME/scdaemon.conf"; } >> "$GPG_FAKE_LOG"
exit 0
"""
FAKE_GPGCONF = """#!/bin/sh
printf 'STOP %s\n' "$(basename "$GNUPGHOME")" >> "$GPG_FAKE_LOG"
exit "${GPG_FAKE_STOP_EXIT:-0}"
"""


def run(mode, stop_exit=0):
    with tempfile.TemporaryDirectory() as d:
        for name, body in (("gpg", FAKE_GPG), ("gpgconf", FAKE_GPGCONF)):
            p = Path(d, name)
            p.write_text(body, encoding="utf-8")
            p.chmod(0o755)
        home = Path(d, "home")
        home.mkdir()
        (home / "scdaemon.conf").write_text("reader-port original\n")
        tmp = Path(d, "tmp")
        tmp.mkdir()
        log = Path(d, "log")
        env = {**os.environ, "PATH": f"{d}:{os.environ['PATH']}",
               "GPG_FAKE_LOG": str(log), "GPG_FAKE_STOP_EXIT": str(stop_exit), "TMPDIR": str(tmp), "HOME": str(home)}
        r = subprocess.run(["bash", str(SCRIPT), mode], env=env,
                           capture_output=True, text=True, timeout=60)
        text = log.read_text() if log.exists() else ""
        return (r, text, (home / "scdaemon.conf").read_text(),
                list(tmp.iterdir()))


class OneVariableAtATime(unittest.TestCase):
    def test_run_isolates_pcsc_then_ccid(self):
        r, log, original, leftovers = run("--run")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("PROFILE pcsc\ndisable-ccid\nMODE 600\n", log)
        self.assertIn("PROFILE ccid\nMODE 600\n", log)  # profil vide
        self.assertNotIn("pcsc-shared\n", log)
        self.assertEqual(original, "reader-port original\n")
        self.assertEqual(leftovers, [])

    def test_previous_agent_stops_before_next_profile(self):
        r, log, _, _ = run("--run")
        self.assertEqual(r.returncode, 0)
        self.assertLess(log.index("STOP pcsc\n"), log.index("PROFILE ccid\n"))

    def test_failed_stop_prevents_next_profile(self):
        r, log, original, leftovers = run("--run", stop_exit=1)
        self.assertNotEqual(r.returncode, 0)
        self.assertNotIn("PROFILE ccid", log)
        self.assertEqual(original, "reader-port original\n")
        self.assertEqual(leftovers, [])

    def test_pcsc_shared_adds_only_the_shared_directive(self):
        r, log, original, leftovers = run("--pcsc-shared")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(log.count("PROFILE"), 1)
        self.assertIn("PROFILE pcsc-shared\ndisable-ccid\npcsc-shared\n", log)
        self.assertEqual(original, "reader-port original\n")
        self.assertEqual(leftovers, [])

    def test_check_touches_nothing(self):
        r, log, original, leftovers = run("--check")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(log, "")
        self.assertEqual(original, "reader-port original\n")
        self.assertEqual(leftovers, [])


if __name__ == "__main__":
    unittest.main()
