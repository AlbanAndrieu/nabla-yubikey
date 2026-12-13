#!/usr/bin/env python3
"""Propose to ansible-workstation the minimal OS prerequisites, without installing.

Prints one JSON matrix (package, command, role, needed by). Only reports
whether each command is on PATH (``shutil.which``): it never runs a tool,
queries a key or card, reads a version, or installs anything. Versions are
deliberately absent: the owner of the OS (ansible-workstation) pins them.
"""
from __future__ import annotations

import shutil
import sys

from probe_common import main_json

# package (Ubuntu), command checked on PATH, role, probes that need it.
MATRIX = (
    ("pcscd", "pcscd", "smart-card daemon (PC/SC)", "applets, openpgp, piv"),
    ("pcsc-tools", "pcsc_scan", "reader detection (optional)", "diagnose-gpg-smartcard"),
    ("opensc", "pkcs11-tool", "PIV/PKCS#11 reading (proposed)", "no current probe"),
    ("libfido2-1 + fido2-tools", "fido2-token", "FIDO2 enumeration (proposed)", "no current probe"),
    ("yubikey-manager", "ykman", "YubiKey inventory and applets", "applets, otp2, ssh-fido2"),
    ("gnupg + scdaemon", "gpg", "OpenPGP and gpg-agent", "openpgp, pass"),
    ("openssh-client", "ssh-keygen", "ed25519-sk keys", "ssh-fido2"),
    ("age", "age", "escrow encryption", "escrow, restore"),
    ("sops (release binary)", "sops", "encrypted files", "restore"),
)


def snapshot() -> dict:
    rows = [{"package": package, "command": command, "role": role, "needed_by": needed,
             "on_path": "FOUND_UNVERIFIED" if shutil.which(command) else "MISSING"}
            for package, command, role, needed in MATRIX]
    return {
        "status": "NO-GO",
        "mode": "OS_PREREQUISITES_PROPOSAL_METADATA_ONLY",
        "owner": "ansible-workstation",
        "matrix": rows,
        "missing": [row["package"] for row in rows if row["on_path"] == "MISSING"],
        "installs_anything": False,
        "versions_pinned": False,
        "hardware_mutation_authorized": False,
    }


def main(argv: list[str] | None = None) -> int:
    return main_json(snapshot, argv, mode="OS_PREREQUISITES_PROPOSAL_METADATA_ONLY")


if __name__ == "__main__":
    sys.exit(main())
