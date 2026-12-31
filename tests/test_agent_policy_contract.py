"""Read-only checks for YubiKey agent policy; hardware-independent."""
from copy import deepcopy
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class AgentPolicyContract(unittest.TestCase):
    def test_hardware_and_secret_guards(self):
        doc = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        for marker in ("PIN/PUK/PIV", "authorized_keys", "BW_SESSION",
                       "AGENT_EXECUTION_MODE=offline",
                       "AGENT_EXECUTION_MODE=workstation",
                       "NOT_RUN", "nabla-compose", "ansible-workstation"):
            with self.subTest(marker=marker):
                self.assertIn(marker, doc)

    def test_pr_reuse_and_batch(self):
        doc = (ROOT / "AGENTS.md").read_text(encoding="utf-8").lower()
        for marker in ("open prs", "reuse the compatible pr",
                       "before editing", "coherent tested batch",
                       "cross-service migration", "never commit directly"):
            with self.subTest(marker=marker):
                self.assertIn(marker, doc)

    def test_small_claude_adapter(self):
        doc = (ROOT / "CLAUDE.md").read_text(encoding="utf-8")
        self.assertIn("@AGENTS.md", doc)
        self.assertLessEqual(len(doc.splitlines()), 16)
        self.assertTrue((ROOT / "docs/agent-pr-workflow.md").is_file())

    def test_agent_skills_frontmatter(self):
        # Le standard Agent Skills exige name = nom du dossier.
        skills = sorted((ROOT / ".agents/skills").glob("*/SKILL.md"))
        self.assertTrue(skills)
        for skill in skills:
            with self.subTest(skill=skill.parent.name):
                head = skill.read_text(encoding="utf-8").split("---")[1]
                self.assertIn(f"\nname: {skill.parent.name}\n", head)
                self.assertIn("\ndescription: ", head)
                self.assertNotIn("/home/coder", skill.read_text(encoding="utf-8"))
        self.assertEqual((ROOT / ".claude/skills").resolve(),
                         (ROOT / ".agents/skills").resolve())


class PassRoutingContract(unittest.TestCase):
    """Oracle de reçus synthétiques, pas un moteur ni une réception PT-01/R2."""

    @classmethod
    def setUpClass(cls):
        fixture = json.loads(
            (ROOT / "tests/fixtures/pass-routing-pt01.json").read_text(encoding="utf-8")
        )
        if fixture["version"] != 1 or fixture["scope"] != "local-contract-only":
            raise AssertionError("Fixture hors du contrat local")
        cls.cases = fixture["cases"]

    def assert_receipt(self, case, receipt):
        """Vérifie une trace fournie sans choisir ni exécuter une tâche."""
        self.assertEqual(receipt["mode"], "offline")
        self.assertEqual(receipt["hardware"], "NOT_RUN")
        if case["requires"]:
            self.assertEqual(receipt["status"], "RUNTIME_WAIT")
            self.assertEqual(receipt["events"], ["admission", "refusal"])
            for field in ("lane", "executor", "model", "gate"):
                self.assertIsNone(receipt[field], field)
            return
        self.assertIn(case["data"], ("public", "synthetic"))
        self.assertEqual(receipt["status"], "ELIGIBLE")
        self.assertEqual(receipt["gate"], ["just", "test"])
        lane, executor, model = {
            "FORMAT": ("maintenance", "CPU", None),
            "DOC": ("delivery", "OpenHands", "GPT-4.1"),
            "CODE": ("delivery", "OpenHands", "Astra"),
        }[case["type"]]
        self.assertEqual((receipt["lane"], receipt["executor"], receipt["model"]),
                         (lane, executor, model))
        events = ["admission"] + (["model"] if model else []) + ["gate"]
        self.assertEqual(receipt["events"], events)

    def test_synthetic_receipts_cover_routes_and_protected_resources(self):
        self.assertEqual(len({case["id"] for case in self.cases}), len(self.cases))
        allowed = {case["type"] for case in self.cases if not case["requires"]}
        self.assertEqual(allowed, {"FORMAT", "DOC", "CODE"})
        resources = {resource for case in self.cases for resource in case["requires"]}
        self.assertEqual(resources, {
            "hardware", "touch", "PIN", "PUK", "key", "secret", "vault",
            "GPG_agent", "SSH_agent", "PCSC", "USB", "PIV", "FIDO2",
            "Vaultwarden", "KeePassXC", "private_file", "HOME",
        })
        for case in self.cases:
            with self.subTest(case=case["id"]):
                self.assert_receipt(case, case["expected"])

    def test_protected_resources_are_refused_for_every_route(self):
        for case in self.cases:
            if not case["requires"]:
                continue
            for kind in ("FORMAT", "DOC", "CODE"):
                with self.subTest(case=case["id"], kind=kind):
                    changed = dict(case, type=kind)
                    self.assert_receipt(changed, case["expected"])
                    for field, value in (
                        ("events", ["model", "admission", "refusal"]),
                        ("events", ["admission", "refusal", "model"]),
                        ("model", "Astra"), ("executor", "CPU"),
                        ("gate", ["just", "test"]), ("status", "ELIGIBLE"),
                    ):
                        receipt = dict(case["expected"], **{field: value})
                        with self.assertRaises(AssertionError):
                            self.assert_receipt(changed, receipt)

    def test_incorrect_route_gate_or_hardware_claim_is_rejected(self):
        for case in self.cases:
            if case["requires"]:
                continue
            for field, value in (
                ("gate", ["just", "check"]), ("gate", None),
                ("events", ["gate", "admission"]),
                ("model", "unexpected"), ("executor", "unexpected"),
                ("lane", "unexpected"), ("mode", "workstation"),
                ("hardware", "TESTED"),
            ):
                with self.subTest(case=case["id"], field=field):
                    receipt = dict(case["expected"], **{field: value})
                    with self.assertRaises(AssertionError):
                        self.assert_receipt(case, receipt)
            private = deepcopy(case)
            private["data"] = "private"
            with self.assertRaises(AssertionError):
                self.assert_receipt(private, private["expected"])

    def test_policy_documents_local_oracle_and_runtime_boundary(self):
        policy = (ROOT / ".agents/skills/nabla-yubikey-dev/SKILL.md").read_text(
            encoding="utf-8")
        for marker in (
            "tests/fixtures/pass-routing-pt01.json", "FORMAT", "GPT-4.1",
            "Astra", "RUNTIME_WAIT", "avant tout appel modèle", "HOME",
            "pas une réception du moteur commun", "just test",
        ):
            with self.subTest(marker=marker):
                self.assertIn(marker, policy)

    def test_native_gate_discovers_contract_without_hardware(self):
        justfile = (ROOT / "justfile").read_text(encoding="utf-8")
        recipe = justfile.split("\ntest:\n", 1)[1].split("\n\n", 1)[0]
        self.assertIn("python3 -m py_compile", recipe)
        self.assertIn("-u YUBIKEY_PRIMARY_SERIAL -u YUBIKEY_BACKUP_SERIAL", recipe)
        self.assertIn("python3 -m unittest discover -s tests -p 'test_*.py'", recipe)
        for command in ("ykman", "gpg", "ssh", "readonly", "just check"):
            self.assertNotIn(command, recipe)


if __name__ == "__main__":
    unittest.main()
