#!/usr/bin/env python3
"""Build a security-catalogue entry from redacted YubiKey compliance metadata.

Offline and read-only: reads one small JSON file given as argument and never
touches hardware, NFS, Vaultwarden or any secret. Only a closed schema is
accepted: booleans, one form-factor enumeration, a firmware major version and
an ISO date. Any other key, free text, serial, fingerprint, path or URL is
refused, so no unique card identity can reach the catalogue or a PR.

stdout: ``COMPLIANCE_ENTRY_OK`` then the canonical JSON entry (exit 0), or
``COMPLIANCE_ENTRY_REFUSED:<reason>`` (exit 1, fail closed). The input is a
human claim: it proves nothing about the real hardware.
"""
from __future__ import annotations

import datetime as dt
import json
import sys
from pathlib import Path

MAX_BYTES = 2048
SCHEMA = "yubikey-compliance/v1"
BOOLEANS = (
    "fido2_pin_set",
    "openpgp_kdf_enabled",
    "piv_9a_present",
    "otp_slot2_configured",
    "paired_backup_key_declared",
)
FORM_FACTORS = frozenset({"usb-a", "usb-c", "usb-a-nfc", "usb-c-nfc", "other"})
KEYS = frozenset(BOOLEANS) | {"schema", "form_factor", "firmware_major", "checked_on"}
MAX_AGE_DAYS = 400


def build(data: object, today: dt.date) -> tuple[str, dict | None]:
    if not isinstance(data, dict):
        return "SCHEMA_INVALID", None
    if set(data) != KEYS:
        return "UNEXPECTED_OR_MISSING_KEYS", None
    if data["schema"] != SCHEMA:
        return "SCHEMA_VERSION_UNSUPPORTED", None
    for name in BOOLEANS:
        if not isinstance(data[name], bool):
            return f"NOT_BOOLEAN:{name}", None
    if not isinstance(data["form_factor"], str) or data["form_factor"] not in FORM_FACTORS:
        return "FORM_FACTOR_NOT_ALLOWED", None
    fw = data["firmware_major"]
    if isinstance(fw, bool) or not isinstance(fw, int) or not 1 <= fw <= 9:
        return "FIRMWARE_MAJOR_INVALID", None
    value = data["checked_on"]
    if not isinstance(value, str):
        return "DATE_INVALID", None
    try:
        stamp = dt.date.fromisoformat(value)
        if value != stamp.isoformat():
            raise ValueError("DATE_INVALID")
    except ValueError:
        return "DATE_INVALID", None
    if stamp > today:
        return "DATE_IN_FUTURE", None
    if (today - stamp).days > MAX_AGE_DAYS:
        return "ATTESTATION_STALE", None
    entry = {k: data[k] for k in sorted(KEYS)}
    entry["source"] = "owner-declared"
    return "OK", entry


def unique_object(pairs: list[tuple[str, object]]) -> dict:
    """Refuser les déclarations contradictoires sans recopier leur contenu."""
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("DUPLICATE_FIELD")
        result[key] = value
    return result


def main(argv: list[str] | None = None, today: dt.date | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 1:
        print("usage: build-compliance-catalog-entry.py COMPLIANCE.json", file=sys.stderr)
        return 2
    path = Path(args[0])
    try:
        if path.is_symlink() or not path.is_file() or path.stat().st_size > MAX_BYTES:
            raise ValueError
        data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
    except (OSError, ValueError):
        print("COMPLIANCE_ENTRY_REFUSED:INPUT_UNREADABLE")
        return 1
    reason, entry = build(data, today or dt.date.today())
    if entry is None:
        print(f"COMPLIANCE_ENTRY_REFUSED:{reason}")
        return 1
    print("COMPLIANCE_ENTRY_OK")
    print(json.dumps(entry, sort_keys=True, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
