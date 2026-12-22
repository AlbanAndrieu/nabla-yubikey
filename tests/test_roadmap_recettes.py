"""Contrat hors ligne des fiches de réception, sans lecture de l'hôte."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
# Même règle que le moteur pass-triage (nabla-openclaw) : seuls les parquages du dernier
# runbook de passe comptent. Une nouvelle trace sans eux rouvrirait les items déjà parqués.
RUNBOOK = sorted((ROOT / "docs/runbooks").glob("*roadmap*.md"))[-1]
SECTIONS = ("Item", "Préconditions", "Commandes", "Critères d'acceptation", "Reçu")


class RoadmapRecettesTests(unittest.TestCase):
    def test_runtime_rows_have_existing_indexed_recettes(self):
        rows = [line for line in RUNBOOK.read_text().splitlines()
                if "| RUNTIME |" in line]
        self.assertGreaterEqual(len(rows), 9)
        index_path = ROOT / "docs/roadmap-recettage.md"
        self.assertTrue(index_path.is_file(), "Index de réception absent")
        index = index_path.read_text()
        paths = set()
        for row in rows:
            with self.subTest(item=row.split("|")[1].strip()):
                links = re.findall(r"\]\((\.\./recettes/[a-z0-9-]+\.md)\)", row)
                self.assertEqual(len(links), 1, "Une fiche par réception")
                path = (RUNBOOK.parent / links[0]).resolve()
                self.assertTrue(path.is_file())
                paths.add(path)
                self.assertIn(f"docs/recettes/{path.name}", index)
                self.assertIn(f"docs/recettes/{path.name}", row)
                text = path.read_text()
                for section in SECTIONS:
                    self.assertRegex(text, rf"(?m)^## {re.escape(section)}$")
                self.assertIn("NOT_RUN", text)
                self.assertIn("Responsable", text)
                self.assertIn("Déclencheur", text)
                self.assertIn("SHA", text)
                commands = text.split("## Commandes\n", 1)[1].split("## ", 1)[0]
                self.assertIn("```bash", commands)
        self.assertEqual(len(paths), len(rows), "Ne pas fusionner des réceptions distinctes")
        self.assertEqual(paths, set((ROOT / "docs/recettes").glob("*.md")))

    def test_main_roadmap_links_index_near_top(self):
        head = "\n".join((ROOT / "docs/roadmap.md").read_text().splitlines()[:40])
        self.assertIn("](roadmap-recettage.md)", head)

    def test_recette_local_links_resolve(self):
        files = list((ROOT / "docs/recettes").glob("*.md"))
        self.assertTrue(files, "Aucune fiche de réception")
        for path in files:
            for link in re.findall(r"\]\(([^)]+)\)", path.read_text()):
                if "://" not in link and not link.startswith("#"):
                    with self.subTest(file=path.name, link=link):
                        self.assertTrue((path.parent / link.split("#")[0]).is_file())


if __name__ == "__main__":
    unittest.main()
