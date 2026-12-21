#!/usr/bin/env python3
"""Compare deux sorties de `diagnose-gpg-smartcard.sh --check`, une par YubiKey.

Hors ligne : lit deux fichiers texte déjà enregistrés (une clé branchée à la
fois), n'appelle ni gpg, ni ykman, ni PC/SC. Seules les lignes de verdict
(✅ / ⚠️) sont retenues ; le reste (versions, chemins, séries) est ignoré.
Codes de sortie : 0 cohérentes, 1 divergentes ou carte non détectée, 2 usage.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

MAX_BYTES = 1_000_000
ANSI = re.compile(r"\x1b\[[0-9;]*m")
CARD_OK = "GnuPG détecte la carte OpenPGP"
# Lignes dépendant de l'hôte, pas de la clé : identiques par construction.
VERDICT = re.compile(r"^(✅|⚠️)\s*(.+)$")


def verdicts(path: Path) -> list[str]:
    if not path.is_file() or path.stat().st_size > MAX_BYTES:
        raise ValueError("fichier illisible ou trop gros")
    text = ANSI.sub("", path.read_text(encoding="utf-8", errors="replace"))
    out = []
    for line in text.splitlines():
        m = VERDICT.match(line.strip())
        if m:
            out.append(f"{m.group(1)} {m.group(2).strip()}")
    return out


def compare(primary: list[str], backup: list[str]) -> tuple[str, list[str]]:
    detail = []
    for label, run in (("primary", primary), ("backup", backup)):
        if (run.count(f"✅ {CARD_OK}") != 1
                or any("GnuPG ne détecte pas la carte" in v for v in run)):
            detail.append(f"{label}: carte OpenPGP non détectée")
    if detail:
        return "GPG_CARD_PAIR_CARD_NOT_DETECTED", detail
    only_p = sorted(set(primary) - set(backup))
    only_b = sorted(set(backup) - set(primary))
    detail += [f"primary seulement: {v}" for v in only_p]
    detail += [f"backup seulement: {v}" for v in only_b]
    if detail:
        return "GPG_CARD_PAIR_DIVERGENT", detail
    return "GPG_CARD_PAIR_CONSISTENT", []


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("Usage: compare-gpg-diagnostic-runs.py <primary.txt> <backup.txt>",
              file=sys.stderr)
        return 2
    try:
        primary, backup = (verdicts(Path(a)) for a in argv)
    except (ValueError, OSError):
        print("GPG_CARD_PAIR_INPUT_INVALID", file=sys.stderr)
        return 2
    status, detail = compare(primary, backup)
    print(status)
    for line in detail:
        print(f"  {line}")
    return 0 if status == "GPG_CARD_PAIR_CONSISTENT" else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
