#!/usr/bin/env python3
"""Alerte d'expiration J-60/J-30/J-7 et refus après révocation (roadmap-vault-pki, P3).

Entrées : certificat PEM **public**, et en option CA + CRL PEM publics. Contrôles
via ``openssl`` (``x509 -checkend``, ``verify -crl_check``), hors ligne.

stdout : ``PIV_CERT_LIFECYCLE:<ÉTAT>`` ; exit 0 pour OK/J-60, 1 sinon (J-30, J-7,
EXPIRED, REVOKED, CRL_INVALID, refus). États d'expiration : ``OK``, ``J-60``,
``J-30``, ``J-7``, ``EXPIRED``. Aucun numéro de série ni sujet n'est affiché.
Ne touche ni YubiKey, Vault ni réseau ; le renouvellement et la publication CRL
réels restent des recettes (NOT_RUN). Corrélation d'audit : l'état est une ligne
stable à journaliser par l'appelant.
"""
from __future__ import annotations

import re
import subprocess
import sys
import tempfile
from pathlib import Path

MAX_BYTES = 65536
DAY = 86400
# (jours, état) du plus urgent au moins urgent : le premier horizon franchi l'emporte
THRESHOLDS = ((0, "EXPIRED"), (7, "J-7"), (30, "J-30"), (60, "J-60"))


def _openssl(*args: str) -> tuple[int, str]:
    try:
        p = subprocess.run(["openssl", *args], capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.TimeoutExpired):
        return 127, ""
    return p.returncode, p.stdout + p.stderr


def _read(path: str) -> str | None:
    try:
        p = Path(path)
        if p.stat().st_size > MAX_BYTES:
            return None
        return p.read_text(encoding="ascii")
    except (OSError, ValueError):
        return None


def expiry_state(cert_path: str) -> str:
    """Retourne l'état le plus urgent ; un certificat illisible donne CERT_UNREADABLE."""
    rc, _ = _openssl("x509", "-in", cert_path, "-noout")
    if rc != 0:
        return "CERT_UNREADABLE"
    # -checkend N : rc 1 si le certificat expire dans N secondes (N=0 : déjà expiré).
    for days, state in THRESHOLDS:
        rc, _ = _openssl("x509", "-in", cert_path, "-noout", "-checkend", str(days * DAY))
        if rc not in (0, 1):
            return "CERT_UNREADABLE"
        if rc == 1:
            return state
    return "OK"


def evaluate(cert: str, ca: str | None = None, crl: str | None = None) -> str:
    for text in (cert, ca or "", crl or ""):
        if "PRIVATE KEY" in text:
            return "PRIVATE_KEY_PRESENT"
    with tempfile.TemporaryDirectory() as d:
        cpath = str(Path(d) / "cert.pem")
        Path(cpath).write_text(cert, encoding="ascii")
        state = expiry_state(cpath)
        if state == "CERT_UNREADABLE":
            return state
        if ca is not None and crl is not None:
            bundle = str(Path(d) / "bundle.pem")
            Path(bundle).write_text(ca + "\n" + crl, encoding="ascii")
            rc, out = _openssl("verify", "-crl_check", "-CAfile", bundle, cpath)
            # Lire les codes de vérification, jamais les noms du certificat.
            errors = {int(code) for code in re.findall(
                r"(?m)^error (\d+) at \d+ depth lookup:", out)}
            if rc != 0 and 23 in errors:
                return "REVOKED"
            if rc != 0 and errors & {3, 5, 8, 11, 12, 15, 16, 33, 35, 36, 44, 54}:
                return "CRL_INVALID"
            if rc != 0 and state != "EXPIRED":
                return "CHAIN_INVALID"
        return state


def main(argv: list[str]) -> int:
    if len(argv) not in (2, 4):
        print("PIV_CERT_LIFECYCLE:USAGE")
        return 1
    texts = [_read(a) for a in argv[1:]]
    if any(t is None for t in texts):
        print("PIV_CERT_LIFECYCLE:UNREADABLE")
        return 1
    state = evaluate(*texts)
    print(f"PIV_CERT_LIFECYCLE:{state}")
    return 0 if state in ("OK", "J-60") else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
