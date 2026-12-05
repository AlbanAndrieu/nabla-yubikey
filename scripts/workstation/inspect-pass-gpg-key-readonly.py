#!/usr/bin/env python3
"""Classify where the encryption subkey of the `pass` key lives (roadmap lot 0).

Reads only `gpg --with-colons --list-secret-keys <id>` (key listing: no PIN, no
card access, no decryption, no agent autostart). The key id comes from
PASS_GPG_ID or the first non-comment line of ~/.password-store/.gpg-id. Neither the id nor
any card serial is printed.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ID_FILE = Path.home() / ".password-store" / ".gpg-id"


def classify(colons: str) -> dict:
    """Count usable encryption subkeys by location from `--with-colons` output."""
    software = card = 0
    for line in colons.splitlines():
        f = line.split(":")
        if f[0] != "ssb" or len(f) < 15:
            continue
        if f[1] in ("r", "e", "d", "i"):  # revoked, expired, disabled, invalid
            continue
        if "e" not in f[11]:
            continue
        if f[14] in ("", "+"):  # "+" = secret material on disk
            software += 1
        else:  # "#" = stub, otherwise card serial
            card += 1
    if card and software:
        state = "ON_CARD_AND_SOFTWARE_COPY"
    elif card:
        state = "ON_CARD_ONLY"
    elif software:
        state = "SOFTWARE_ONLY"
    else:
        state = "NO_ENCRYPTION_SUBKEY"
    return {"state": state, "card_stubs": card, "software_subkeys": software}


def key_id() -> str | None:
    env = os.environ.get("PASS_GPG_ID", "").strip()
    if env:
        return env
    try:
        lines = ID_FILE.read_text().splitlines()
    except (OSError, UnicodeError):
        return None
    for line in lines:  # like pass: skip blank lines and comments
        line = line.strip()
        if line and not line.startswith("#"):
            return line
    return None


def probe(ident: str | None) -> dict:
    if not shutil.which("gpg"):
        return {"state": "TOOL_MISSING"}
    if not ident or ident.startswith("-"):
        return {"state": "UNKNOWN"}
    try:
        out = subprocess.run(
            ["gpg", "--batch", "--no-tty", "--with-colons", "--list-secret-keys", ident],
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
        print("No arguments supported", file=sys.stderr)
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
