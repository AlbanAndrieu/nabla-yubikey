#!/usr/bin/env python3
"""Vérifie hors ligne la chaîne CSR -> certificat signé (roadmap-vault-pki, P2).

Entrées : trois fichiers PEM **publics** (CSR, certificat feuille émis par
``pki/sign/<role>``, CA de confiance). Contrôles via ``openssl`` : aucune clé
privée présente, signature de la CSR valide, clé publique CSR == certificat,
chaîne valide pour l'usage ``sslclient``, EKU clientAuth.

stdout : ``PIV_CSR_CHAIN_OK`` (exit 0) ou ``PIV_CSR_CHAIN_REFUSED:<raison>``
(exit 1, échec fermé). Ne touche ni YubiKey, ni Vault, ni réseau. La
non-exportabilité de la clé n'est PAS prouvable ici (attestation F9 sur la
carte : recette matérielle distincte, NOT_RUN).
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

MAX_BYTES = 16384
EKU_CLIENT = "TLS Web Client Authentication"
ALLOWED_EKU = frozenset({EKU_CLIENT, "E-mail Protection", "Code Signing"})


def _openssl(*args: str) -> tuple[int, str]:
    try:
        p = subprocess.run(["openssl", *args], capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.TimeoutExpired):
        return 127, ""
    return p.returncode, p.stdout


def _read(path: str) -> str | None:
    try:
        p = Path(path)
        if p.stat().st_size > MAX_BYTES:
            return None
        return p.read_text(encoding="ascii")
    except (OSError, ValueError):
        return None


def evaluate(csr: str, cert: str, ca: str) -> str:
    for text in (csr, cert, ca):
        if "PRIVATE KEY" in text:
            return "PRIVATE_KEY_PRESENT"
    if "BEGIN CERTIFICATE REQUEST" not in csr and "BEGIN NEW CERTIFICATE REQUEST" not in csr:
        return "CSR_NOT_PEM"
    with tempfile.TemporaryDirectory() as d:
        paths = {}
        for name, text in (("csr", csr), ("cert", cert), ("ca", ca)):
            paths[name] = str(Path(d) / f"{name}.pem")
            Path(paths[name]).write_text(text, encoding="ascii")
        rc, _ = _openssl("req", "-in", paths["csr"], "-noout", "-verify")
        if rc != 0:
            return "CSR_SIGNATURE_INVALID"
        rc1, pub_csr = _openssl("req", "-in", paths["csr"], "-noout", "-pubkey")
        rc2, pub_cert = _openssl("x509", "-in", paths["cert"], "-noout", "-pubkey")
        if rc2 != 0 or rc1 != 0 or not pub_csr.strip():
            return "CERT_UNREADABLE"
        if pub_csr.strip() != pub_cert.strip():
            return "PUBLIC_KEY_MISMATCH"
        rc, _ = _openssl("verify", "-CAfile", paths["ca"], "-purpose", "sslclient", paths["cert"])
        if rc != 0:
            return "CHAIN_INVALID"
        rc, ext = _openssl("x509", "-in", paths["cert"], "-noout", "-ext", "extendedKeyUsage")
        lines = ext.strip().splitlines()
        usages = {usage.strip() for line in lines[1:] for usage in line.split(",")}
        if rc != 0 or EKU_CLIENT not in usages:
            return "EKU_CLIENTAUTH_MISSING"
        if not usages <= ALLOWED_EKU:
            return "EKU_NOT_ALLOWED"
    return "OK"


def main(argv: list[str]) -> int:
    if len(argv) != 4:
        print("PIV_CSR_CHAIN_REFUSED:USAGE")
        return 1
    texts = [_read(a) for a in argv[1:]]
    if any(t is None for t in texts):
        print("PIV_CSR_CHAIN_REFUSED:UNREADABLE")
        return 1
    reason = evaluate(*texts)
    if reason != "OK":
        print(f"PIV_CSR_CHAIN_REFUSED:{reason}")
        return 1
    print("PIV_CSR_CHAIN_OK")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
