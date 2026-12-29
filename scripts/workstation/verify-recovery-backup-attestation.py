#!/usr/bin/env python3
"""Evaluate a redacted attestation of the independent recovery-backup policy.

Offline and read-only: reads one small JSON file given as argument and never
touches hardware, NFS, Vaultwarden or any secret. The file may contain only the
booleans below and an ISO date; any other key (path, URL, passphrase, serial...)
is refused so that no sensitive value can transit through this tool or a PR.

Verdicts (stdout, one line): ``RECOVERY_BACKUP_INDEPENDENT_ATTESTED`` (exit 0)
or ``RECOVERY_BACKUP_NOT_INDEPENDENT:<reason>`` (exit 1, fail closed).
The attestation is a human claim: it proves nothing about the real hardware.
"""
from __future__ import annotations

import datetime as dt
import json
import sys
from pathlib import Path

MAX_BYTES = 4096
BOOLEANS = (
    "passphrase_stored_outside_sandisk",
    "passphrase_access_independent_of_backed_up_key",
    "passphrase_survives_nas_outage",
    "passphrase_retrieval_tested_from_independent_support",
    "encrypted_copy_outside_nas",
    "restore_proven_from_copy_outside_nas",
)
KEYS = frozenset(BOOLEANS) | {"checked_on"}
MAX_AGE_DAYS = 400


def evaluate(data: object, today: dt.date) -> str:
    if not isinstance(data, dict):
        return "RECOVERY_BACKUP_NOT_INDEPENDENT:SCHEMA_INVALID"
    if set(data) != KEYS:
        return "RECOVERY_BACKUP_NOT_INDEPENDENT:UNEXPECTED_OR_MISSING_KEYS"
    for name in BOOLEANS:
        if not isinstance(data[name], bool):
            return f"RECOVERY_BACKUP_NOT_INDEPENDENT:NOT_BOOLEAN:{name}"
    # Exiger une date calendaire explicite, sans coercition d'un nombre JSON.
    value = data["checked_on"]
    if not isinstance(value, str):
        return "RECOVERY_BACKUP_NOT_INDEPENDENT:DATE_INVALID"
    try:
        stamp = dt.date.fromisoformat(value)
        if value != stamp.isoformat():
            raise ValueError("DATE_INVALID")
    except ValueError:
        return "RECOVERY_BACKUP_NOT_INDEPENDENT:DATE_INVALID"
    if stamp > today:
        return "RECOVERY_BACKUP_NOT_INDEPENDENT:DATE_IN_FUTURE"
    if (today - stamp).days > MAX_AGE_DAYS:
        return "RECOVERY_BACKUP_NOT_INDEPENDENT:ATTESTATION_STALE"
    for name in BOOLEANS:
        if data[name] is not True:
            return f"RECOVERY_BACKUP_NOT_INDEPENDENT:{name}=false"
    return "RECOVERY_BACKUP_INDEPENDENT_ATTESTED"


def unique_object(pairs: list[tuple[str, object]]) -> dict:
    """Refuser tout champ répété sans publier sa valeur."""
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("DUPLICATE_FIELD")
        result[key] = value
    return result


def main(argv: list[str] | None = None, today: dt.date | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 1:
        print("usage: verify-recovery-backup-attestation.py ATTESTATION.json",
              file=sys.stderr)
        return 2
    path = Path(args[0])
    try:
        if path.is_symlink() or not path.is_file() or path.stat().st_size > MAX_BYTES:
            raise ValueError
        # Borner aussi la lecture : le fichier peut grandir après le stat.
        with path.open("rb") as stream:
            raw = stream.read(MAX_BYTES + 1)
        if len(raw) > MAX_BYTES:
            raise ValueError
        data = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_object)
    except (OSError, ValueError):
        print("RECOVERY_BACKUP_NOT_INDEPENDENT:ATTESTATION_UNREADABLE")
        return 1
    verdict = evaluate(data, today or dt.date.today())
    print(verdict)
    return 0 if verdict == "RECOVERY_BACKUP_INDEPENDENT_ATTESTED" else 1


if __name__ == "__main__":
    sys.exit(main())
