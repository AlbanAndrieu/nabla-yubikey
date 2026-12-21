"""Comparaison hors ligne de deux diagnostics GPG (une YubiKey à la fois)."""
import importlib.util
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/workstation/compare-gpg-diagnostic-runs.py"
spec = importlib.util.spec_from_file_location("cmp_gpg", SCRIPT)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

GOOD = "\x1b[32m✅ GnuPG détecte la carte OpenPGP\x1b[0m\n✅ pcscd présent\nSerial 12345678\n"


def run(a: str, b: str):
    with tempfile.TemporaryDirectory() as d:
        pa, pb = Path(d, "a.txt"), Path(d, "b.txt")
        pa.write_text(a, encoding="utf-8")
        pb.write_text(b, encoding="utf-8")
        return subprocess.run([sys.executable, str(SCRIPT), str(pa), str(pb)],
                              capture_output=True, text=True)


class CompareRuns(unittest.TestCase):
    def test_consistent_and_serial_ignored(self):
        r = run(GOOD, GOOD.replace("12345678", "87654321"))
        self.assertEqual(r.returncode, 0)
        self.assertEqual(r.stdout.strip(), "GPG_CARD_PAIR_CONSISTENT")
        self.assertNotIn("8765", r.stdout)

    def test_divergent_lists_only_verdict_lines(self):
        r = run(GOOD, GOOD + "⚠️ scdaemon ne répond pas correctement à GETINFO\n")
        self.assertEqual(r.returncode, 1)
        self.assertIn("GPG_CARD_PAIR_DIVERGENT", r.stdout)
        self.assertIn("backup seulement", r.stdout)

    def test_card_not_detected_blocks(self):
        r = run(GOOD, "⚠️ GnuPG ne détecte pas la carte (sortie volontairement masquée)\n")
        self.assertEqual(r.returncode, 1)
        self.assertIn("GPG_CARD_PAIR_CARD_NOT_DETECTED", r.stdout)
        self.assertIn("backup: carte OpenPGP non détectée", r.stdout)

    def test_bad_usage_and_missing_file(self):
        r = subprocess.run([sys.executable, str(SCRIPT), "/nonexistent", "/nonexistent"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)
        self.assertIn("GPG_CARD_PAIR_INPUT_INVALID", r.stderr)
        r = subprocess.run([sys.executable, str(SCRIPT)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)

    def test_card_success_must_be_exact_and_unique(self):
        for text in ("✅ GnuPG détecte la carte OpenPGP peut-être\n",
                     GOOD + "✅ GnuPG détecte la carte OpenPGP\n",
                     GOOD + "⚠️ GnuPG ne détecte pas la carte (sortie volontairement masquée)\n"):
            with self.subTest(text=text):
                r = run(text, text)
                self.assertEqual(r.returncode, 1)
                self.assertIn("GPG_CARD_PAIR_CARD_NOT_DETECTED", r.stdout)

    def test_recipe_references_existing_script(self):
        self.assertIn("scripts/workstation/compare-gpg-diagnostic-runs.py",
                      (ROOT / "compose.just").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
