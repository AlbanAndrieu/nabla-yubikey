"""Offline dependency automation contract; does not interact with hardware."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class DependencyAutomation(unittest.TestCase):
    def test_patch_and_minor_only(self):
        config = json.loads((ROOT / "renovate.json").read_text())
        self.assertFalse(config["automerge"])
        self.assertFalse(config["ignoreTests"])
        self.assertFalse(config["platformAutomerge"])
        self.assertEqual(config["packageRules"][0]["matchUpdateTypes"], ["minor", "patch"])
        self.assertTrue(config["packageRules"][0]["automerge"])
        self.assertFalse(config["packageRules"][1]["automerge"])
        self.assertFalse((ROOT / ".github/dependabot.yml").exists())

    def test_dependabot_requires_enforced_checks(self):
        workflow = (ROOT / ".github/workflows/dependabot-automerge.yml").read_text()
        for value in ("dependabot[bot]", "version-update:semver-patch",
                      "version-update:semver-minor", "required_status_checks",
                      "--match-head-commit", "allow_auto_merge"):
            self.assertIn(value, workflow)
        self.assertNotIn("pull_request_target", workflow)


if __name__ == "__main__":
    unittest.main()
