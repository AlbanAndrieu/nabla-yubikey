"""Journaux pcscd/gpg-agent du diagnostic GPG : nettoyés, sans carte (hors ligne)."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/workstation/diagnose-gpg-smartcard.sh"
FAKE = """#!/bin/sh
case "$*" in
  *--user*) printf '%s\\n' "$GPG_FAKE_USER_LOG" ;;
  *) printf '%s\\n' "$GPG_FAKE_SYS_LOG" ;;
esac
exit "$GPG_FAKE_JOURNAL_EXIT"
"""


def run(sys_log="", user_log="", journal_exit=0):
    with tempfile.TemporaryDirectory() as d:
        stub = Path(d, "journalctl")
        stub.write_text(FAKE, encoding="utf-8")
        stub.chmod(0o755)
        # Tous les accès hôte sont simulés, y compris gpgconf et systemctl.
        for name in ("gpg", "gpgconf", "systemctl"):
            tool = Path(d, name)
            output = "printf '%s\\n' /mnt/private-fixture/gnupg\n" if name == "gpgconf" else ""
            tool.write_text("#!/bin/sh\n" + output + "exit 0\n", encoding="utf-8")
            tool.chmod(0o755)
        env = {**os.environ, "PATH": f"{d}:{os.environ['PATH']}",
               "GPG_FAKE_SYS_LOG": sys_log, "GPG_FAKE_USER_LOG": user_log,
               "HOME": d, "GNUPGHOME": d,
               "GPG_FAKE_JOURNAL_EXIT": str(journal_exit)}
        return subprocess.run(["bash", str(SCRIPT), "--readonly"], env=env,
                              capture_output=True, text=True, timeout=60)


class JournalSummary(unittest.TestCase):
    def test_errors_are_sanitized(self):
        r = run("Dec 15 10:00:00 host pcscd[1]: error opening /home/alban/.gnupg "
                "serial 12345678 id ABCDEF0123456789ABCDEF contact a@b.fr 10.0.0.5")
        self.assertEqual(r.returncode, 0, r.stderr)
        out = r.stdout
        self.assertIn("1 ligne(s) d'erreur", out)
        for leak in ("alban", "12345678", "ABCDEF0123456789", "a@b.fr", "10.0.0.5"):
            self.assertNotIn(leak, out)
        self.assertIn("ERROR_REPORTED", out)

    def test_arbitrary_error_payload_is_never_shared(self):
        for payload in ("/mnt/private-fixture/key", "2001:db8::42", "serial XY-123",
                        "opaque-private-fixture", "\x1b[31mprivate-fixture"):
            with self.subTest(payload=payload):
                r = run("error opening " + payload)
                self.assertNotIn(payload, r.stdout)
                self.assertIn("1 ligne(s) d'erreur", r.stdout)

    def test_gnupg_directory_is_not_disclosed(self):
        r = run()
        self.assertNotIn("/mnt/private-fixture/gnupg", r.stdout)
        self.assertIn("chemin masqué", r.stdout)

    def test_failed_read_is_not_reported_as_clean(self):
        r = run("agent ready", journal_exit=1)
        self.assertNotIn("aucune erreur", r.stdout)
        self.assertIn("pas une preuve de panne", r.stdout)

    def test_only_five_error_categories_are_printed(self):
        r = run("\n".join("error no such device" for _ in range(8)))
        self.assertIn("8 ligne(s) d'erreur", r.stdout)
        self.assertEqual(r.stdout.count("   | "), 5)

    def test_error_categories_use_a_closed_vocabulary(self):
        r = run("no such device\naccess denied\nconnection refused\ntimeout\nfailed")
        categories = [line.strip()[2:] for line in r.stdout.splitlines()
                      if line.startswith("   | ")]
        self.assertEqual(categories, ["DEVICE_UNAVAILABLE", "ACCESS_REFUSED",
                                      "ACCESS_REFUSED", "TIMEOUT", "ERROR_REPORTED"])

    def test_clean_journal(self):
        r = run("started fine", "agent ready")
        self.assertIn("Journal pcscd : aucune erreur", r.stdout)
        self.assertIn("Journal gpg-agent (utilisateur) : aucune erreur", r.stdout)

    def test_empty_journal_is_not_a_failure_claim(self):
        r = run("", "")
        self.assertIn("pas une preuve de panne", r.stdout)
        self.assertEqual(r.returncode, 0)

    def test_no_card_or_restart_command(self):
        text = SCRIPT.read_text(encoding="utf-8")
        self.assertNotRegex(text, r"systemctl\s+(restart|stop|disable|start)")


if __name__ == "__main__":
    unittest.main()
