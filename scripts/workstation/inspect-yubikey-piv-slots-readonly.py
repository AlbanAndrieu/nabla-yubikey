#!/usr/bin/env python3
"""Inventaire PIV en lecture seule : slots 9A/9C/9D/9E et 82-95 (roadmap-vault-pki P0).

Pour chaque slot : `CERT_PRESENT` (certificat X.509 visible), `KEY_POSSIBLE`
(métadonnées de clé sans certificat : ne pas déduire l'absence de clé de
l'absence de certificat), `EMPTY_CONFIRMED` ou `UNKNOWN`. Seules des données
non identifiantes sortent : type de clé, date d'expiration. Ni sujet, ni issuer,
ni numéro de série de certificat, ni PIN, ni écriture. Une seule YubiKey connectée.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

_SRC = Path(__file__).with_name("inspect-yubikey-applications-readonly.py")
_spec = importlib.util.spec_from_file_location("yubikey_applet_inventory_base", _SRC)
base = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = base
_spec.loader.exec_module(base)

DEVICES = base.DEVICES
SLOTS = ("9a", "9c", "9d", "9e") + tuple(f"{n:x}" for n in range(0x82, 0x96))
HEADER = re.compile(r"(?im)^\s*Slot ([0-9A-F]{2}) \([A-Z0-9_ ]+\):\s*$")
NOT_AFTER = re.compile(r"(?im)^\s*Not after:\s*(\d{4}-\d{2}-\d{2})")
KEYTYPE = re.compile(r"(?im)^\s*(?:Private key type|Public key type|Key type):\s*([A-Z0-9]+)\s*$")


def query(serial: str, *args: str) -> tuple[int, str]:
    allowed = {("list", "--serials"), ("--device", serial, "info"),
               ("--device", serial, "piv", "info")}
    allowed.update(("--device", serial, "piv", "keys", "info", s) for s in SLOTS)
    if serial not in DEVICES or args not in allowed:
        raise ValueError("operation not permitted")
    done = subprocess.run(["ykman", *args], stdin=subprocess.DEVNULL, capture_output=True,
                          text=True, timeout=12, check=False)
    if len(done.stdout) > 65536 or len(done.stderr) > 32768:
        return 3, ""
    if done.stderr.strip():
        if len(args) == 6:
            return done.returncode, "\n".join(p for p in (done.stdout.strip(), done.stderr.strip()) if p)
        return 3, ""
    return done.returncode, done.stdout


def parse_certificates(info: str) -> dict[str, dict]:
    """Slots avec certificat dans `ykman piv info`, sans aucune donnée d'identité."""
    certs: dict[str, dict] = {}
    parts = HEADER.split(info)
    for slot, body in zip(parts[1::2], parts[2::2]):
        if not re.search(r"(?im)^\s*(?:Subject DN|Fingerprint|Not after):", body):
            continue
        end = NOT_AFTER.search(body)
        kind = KEYTYPE.search(body)
        certs[slot.lower()] = {"not_after": end.group(1) if end else "UNKNOWN",
                               "key_type": kind.group(1) if kind else "UNKNOWN"}
    return certs


def classify(cert: dict | None, key_state: str) -> str:
    if cert is not None:
        return "CERT_PRESENT"
    if key_state == "OCCUPIED_METADATA":
        return "KEY_POSSIBLE"
    if key_state == "EMPTY_CONFIRMED":
        return "EMPTY_CONFIRMED"
    return "UNKNOWN"


def snapshot(serial: str) -> tuple[dict, int]:
    result = {"serial": serial, "reason": "IDENTITY_NOT_VERIFIED", "slots": {},
              "status": "NO-GO", "hardware_mutation_authorized": False}
    try:
        code, devices = query(serial, "list", "--serials")
        if code != 0 or devices.splitlines() != [serial]:
            return result, 3
        code, info = query(serial, "--device", serial, "info")
        if code != 0 or base.SERIAL.findall(info) != [serial]:
            return result, 3
        code, piv = query(serial, "--device", serial, "piv", "info")
        if code != 0 or not piv.strip() or base.ERROR.search(piv):
            result["reason"] = "PIV_METADATA_UNAVAILABLE"
            return result, 3
        certs = parse_certificates(piv)
        for slot in SLOTS:
            code, out = query(serial, "--device", serial, "piv", "keys", "info", slot)
            entry = {"state": classify(certs.get(slot), base.slot_state(slot, code, out))}
            if slot in certs:
                entry.update(certs[slot])
            result["slots"][slot.upper()] = entry
        unknown = any(v["state"] == "UNKNOWN" for v in result["slots"].values())
        result["reason"] = "PARTIAL_SLOT_INVENTORY" if unknown else "PUBLIC_INVENTORY_ONLY"
        return result, 3 if unknown else 0
    except (FileNotFoundError, OSError, subprocess.TimeoutExpired, UnicodeError, ValueError):
        result["reason"] = "READER_OR_TOOL_ERROR"
        return result, 3


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--serial", required=True, choices=sorted(DEVICES))
    result, code = snapshot(parser.parse_args().serial)
    print(json.dumps(result, sort_keys=True))
    return code


if __name__ == "__main__":
    sys.exit(main())
