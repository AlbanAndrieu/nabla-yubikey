"""Contrat « un seul owner » : les diagnostics matériels vivent sous
scripts/workstation/ ; rien d'autre ne pilote une YubiKey. Hors ligne."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
HARDWARE_CLI = re.compile(
    r"(?m)^\s*(?:sudo\s+)?(ykman|gpg2?|gpg-connect-agent|fido2-token|"
    r"pcsc_scan|scdaemon|ssh-keygen|opensc-tool|pkcs15-tool)\b|"
    r"subprocess\.\w+\(\s*\[\s*[\"'](ykman|gpg2?|fido2-token|ssh-keygen)[\"']"
)
RECIPE_FILES = ("justfile", "compose.just")


class SingleDiagnosticOwner(unittest.TestCase):
    def test_no_hardware_cli_outside_workstation(self):
        offenders = []
        for sub in ("scripts/ops", "scripts/lib"):
            for path in (ROOT / sub).rglob("*"):
                if path.suffix in {".py", ".sh"} and HARDWARE_CLI.search(
                        path.read_text(encoding="utf-8")):
                    offenders.append(str(path.relative_to(ROOT)))
        for name in RECIPE_FILES:
            if HARDWARE_CLI.search((ROOT / name).read_text(encoding="utf-8")):
                offenders.append(name)
        self.assertEqual(offenders, [])

    def test_recipes_only_call_owned_scripts(self):
        for name in RECIPE_FILES:
            text = (ROOT / name).read_text(encoding="utf-8")
            for ref in re.findall(r"scripts/[A-Za-z0-9_./-]+", text):
                with self.subTest(recipe=name, ref=ref):
                    self.assertTrue(
                        ref.startswith(("scripts/workstation/",
                                        "scripts/ops/"))
                        or ref == "scripts/ops/",
                        ref)
                    if not ref.endswith("/"):
                        self.assertTrue((ROOT / ref).is_file(), ref)

    def test_hardware_probes_do_not_live_elsewhere(self):
        stray = [str(p.relative_to(ROOT)) for p in ROOT.rglob("*")
                 if p.suffix in {".py", ".sh"}
                 and re.search(r"(inspect|diagnose|probe)-", p.name)
                 and ".git" not in p.parts
                 and "scripts/workstation" not in p.as_posix()
                 and "scripts/ops" not in p.as_posix()]  # comparateurs de fixtures
        self.assertEqual(stray, [])

    def test_no_automatic_write_recipe_in_default_check(self):
        text = (ROOT / "justfile").read_text(encoding="utf-8")
        line = next(l for l in text.splitlines() if l.startswith("check:"))
        for forbidden in ("enroll", "piv82", "provision", "keytocard"):
            self.assertNotIn(forbidden, line)


if __name__ == "__main__":
    unittest.main()
