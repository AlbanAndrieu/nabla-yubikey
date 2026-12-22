#!/usr/bin/env python3
"""Vérifie hors ligne le runbook de reprise PKI (roadmap-vault-pki, P4).

Contrôles : les cinq scénarios et les garde-fous sont présents, chaque scénario
déclare son exercice ``NOT_RUN`` ou ``DONE``, les liens relatifs existent, et
aucun bloc de clé privée PEM n'apparaît. stdout : ``PKI_RECOVERY_RUNBOOK_OK`` ou
``PKI_RECOVERY_RUNBOOK_FAIL:<motif>`` (exit 1). Aucun accès matériel ni réseau.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

DEFAULT = Path(__file__).resolve().parents[2] / "docs/runbooks/pki-recovery-vault-yubikey.md"
SCENARIOS = ("perte de la clé", "remplacement", "backup de la CA", "indisponibilité Vault", "restauration des données chiffrées")
PRIVATE = re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----|AGE-SECRET-KEY-")


def check(path: Path) -> str | None:
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return "illisible"
    if PRIVATE.search(text):
        return "clé privée"
    for name in SCENARIOS:
        m = re.search(rf"^## Scénario : {re.escape(name)}\n(.*?)(?=^## |\Z)", text, re.S | re.M)
        if not m:
            return f"scénario absent {name}"
        if not re.search(r"\bExercice(?: de restauration)?[ \t]*:[ \t]*(?:NOT_RUN|DONE)\b", m.group(1)):
            return f"exercice non déclaré {name}"
    if "## Garde-fous" not in text:
        return "garde-fous absents"
    for link in re.findall(r"\]\(([^)#:]+\.md)\)", text):
        if not (path.parent / link).is_file():
            return f"lien cassé {link}"
    return None


def main(argv: list[str]) -> int:
    err = check(Path(argv[1]) if len(argv) > 1 else DEFAULT)
    print("PKI_RECOVERY_RUNBOOK_OK" if err is None else f"PKI_RECOVERY_RUNBOOK_FAIL:{err}")
    return 0 if err is None else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
