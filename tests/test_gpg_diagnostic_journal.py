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
"""


def run(sys_log="", user_log=""):
    with tempfile.TemporaryDirectory() as d:
        stub = Path(d, "journalctl")
        stub.write_text(FAKE, encoding="utf-8")
        stub.chmod(0o755)
        # Intercepter aussi les commandes hôte : aucune lecture GPG/systemd réelle.
        for name, body in {
            "gpg": "#!/bin/sh\nprintf 'gpg (fixture) 2.4.8\\n'\n",
            "gpgconf": "#!/bin/sh\nprintf '%s\\n' '/srv/fixture-privee/gnupg'\n",
            "systemctl": "#!/bin/sh\necho inactive\n",
        }.items():
            command = Path(d, name)
            command.write_text(body, encoding="utf-8")
            command.chmod(0o755)
        env = {**os.environ, "PATH": f"{d}:{os.environ['PATH']}",
               "GPG_FAKE_SYS_LOG": sys_log, "GPG_FAKE_USER_LOG": user_log,
               "HOME": d, "GNUPGHOME": str(Path(d, "gnupg"))}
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
        self.assertIn("<hex>", out)

    def test_private_paths_outside_home_are_sanitized(self):
        r = run("error opening /srv/fixture-privee/keyring and /mnt/fixture-volume/socket")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("fixture-privee", r.stdout)
        self.assertNotIn("fixture-volume", r.stdout)
        self.assertIn("<chemin>", r.stdout)

    def test_gpg_home_is_not_printed(self):
        r = run("started fine", "agent ready")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("/srv/fixture-privee/gnupg", r.stdout)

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
