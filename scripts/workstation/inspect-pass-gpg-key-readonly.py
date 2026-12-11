#!/usr/bin/env python3
"""Décrire la référence locale de la sous-clé de chiffrement utilisée par pass.

Lecture de la liste GnuPG, sans PIN, déchiffrement ni démarrage automatique
de l'agent. Le diagnostic ne prouve ni la présence physique d'une carte,
ni la restauration, ni le déverrouillage de Vaultwarden. Aucun identifiant
ni numéro de série n'est publié. Un seul destinataire explicite est pris en charge.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ID_FILE = Path.home() / ".password-store" / ".gpg-id"


def classify(colons: str) -> dict:
    """Interpréter le champ 15 documenté par GnuPG ; échouer en cas de doute."""
    software = card = unknown = 0
    primary = 0
    for line in colons.splitlines():
        f = line.split(":")
        if f[0] == "sec":
            primary += 1
            if len(f) > 1 and f[1] in ("r", "e", "d", "i"):
                unknown += 1  # clé primaire inutilisable : jamais ON_CARD_ONLY
        if f[0] != "ssb" or len(f) < 15:
            continue
        if f[1] in ("r", "e", "d", "i"):  # révoquée, expirée, désactivée, invalide
            continue
        if "e" not in f[11]:
            continue
        # GnuPG doc/DETAILS : "+" = secret présent, "#" = simple talon,
        # numéro de jeton OpenPGP = référence locale (pas présence physique).
        if f[14] == "+":
            software += 1
        elif re.fullmatch(r"[0-9A-Fa-f]{32}", f[14]):
            card += 1
        else:
            unknown += 1
    if unknown or primary > 1 or (primary != 1 and (card or software)):
        state = "UNKNOWN"
    elif card and software:
        state = "ON_CARD_AND_SOFTWARE_COPY"
    elif card:
        state = "ON_CARD_ONLY"
    elif software:
        state = "SOFTWARE_ONLY"
    else:
        state = "NO_ENCRYPTION_SUBKEY"
    return {"state": state, "card_stubs": card, "software_subkeys": software, "unknown_subkeys": unknown}


def valid_id(ident: str | None) -> str | None:
    """Refuser un identifiant vide, trop long ou contenant un caractère de contrôle."""
    if ident and len(ident) <= 256 and ident.isprintable() and not ident.startswith("-"):
        return ident
    return None


def key_id() -> str | None:
    return valid_id(_raw_key_id())


def _raw_key_id() -> str | None:
    env = os.environ.get("PASS_GPG_ID", "").strip()
    if env:
        return env
    if os.environ.get("PASSWORD_STORE_DIR") or os.environ.get("PASSWORD_STORE_GPG_KEY"):
        return None  # configuration pass non résolue par ce diagnostic racine
    try:
        lines = ID_FILE.read_text().splitlines()
    except (OSError, UnicodeError):
        return None
    # Ne pas prétendre couvrir tout pass : plusieurs destinataires ou un
    # magasin différent exigent un diagnostic explicite, pas le premier ID.
    ids = [line.strip() for line in lines if line.strip() and not line.lstrip().startswith("#")]
    return ids[0] if len(ids) == 1 else None


def probe(ident: str | None) -> dict:
    if not shutil.which("gpg"):
        return {"state": "TOOL_MISSING"}
    if not valid_id(ident):
        return {"state": "UNKNOWN"}
    try:
        out = subprocess.run(
            ["gpg", "--batch", "--no-tty", "--no-autostart", "--with-colons", "--list-secret-keys", ident],
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True, check=False, timeout=10,
        )
    except (OSError, UnicodeError, subprocess.TimeoutExpired):
        return {"state": "UNKNOWN"}
    if out.returncode != 0 or len(out.stdout) > 65536:
        return {"state": "UNKNOWN"}
    return classify(out.stdout)


def main() -> int:
    if len(sys.argv) != 1:
        print("Aucun argument accepté", file=sys.stderr)
        return 2
    result = probe(key_id())
    print(json.dumps({
        "status": "NO-GO",
        "pass_key": result,
        "two_cards_verified": False,
        "hardware_mutation_authorized": False,
    }, sort_keys=True))
    return 0 if result["state"] == "ON_CARD_ONLY" else 3


if __name__ == "__main__":
    sys.exit(main())
