"""Contrat inter-dépôts PAM : nabla-yubikey ne modifie jamais PAM.
Ansible (ansible-workstation) possède /etc/pam.d et ne fait que l'auditer ici ;
Compose n'y touche pas. Hors ligne, aucune lecture matériel."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
CODE = {".py", ".sh", ".just"}
MUTATION = re.compile(
    r"pam-auth-update|authselect|pamu2fcfg[^\n]*(>>?|\btee\b)|"
    r"(>>?|\btee\b|\bsed -i\b|\bcp\b|\bmv\b|\binstall\b)[^\n]*/etc/pam\.d|"
    r"/etc/pam\.d[^\n]*(>>?|\btee\b)|"
    r"open\([^)]*/etc/pam\.d[^)]*[\"'][wa]"
)


def sources():
    for p in ROOT.rglob("*"):
        if ".git" in p.parts or "tests" in p.parts or "__pycache__" in p.parts:
            continue
        if p.is_file() and (p.suffix in CODE or p.name in {"justfile"}):
            yield p


class PamContract(unittest.TestCase):
    def test_no_pam_mutation_in_code_or_recipes(self):
        offenders = [str(p.relative_to(ROOT)) for p in sources()
                     if MUTATION.search(p.read_text(encoding="utf-8"))]
        self.assertEqual(offenders, [])

    def test_probes_report_pam_fallback_unverified(self):
        text = (ROOT / "scripts/workstation/diagnose-yubikey-readonly-batch.py"
                ).read_text(encoding="utf-8")
        self.assertIn('"pam_fallback": "NOT_VERIFIED"', text)
        self.assertIn("PAM_FALLBACK_NOT_VERIFIED", text)

    def test_audit_script_declares_no_pam_change(self):
        text = (ROOT / "scripts/workstation/audit-yubikey-capabilities.sh"
                ).read_text(encoding="utf-8")
        self.assertIn("Aucune opération de provisionnement ou modification PAM", text)

    def test_mutation_regex_catches_violations(self):
        for bad in ("echo x >> /etc/pam.d/sudo", "pam-auth-update --enable u2f",
                    "sudo tee /etc/pam.d/login", "pamu2fcfg >> ~/.config/Yubico/u2f_keys"):
            with self.subTest(bad=bad):
                self.assertTrue(MUTATION.search(bad))
        self.assertFalse(MUTATION.search('for tool in gpg pamu2fcfg age; do'))


if __name__ == "__main__":
    unittest.main()
