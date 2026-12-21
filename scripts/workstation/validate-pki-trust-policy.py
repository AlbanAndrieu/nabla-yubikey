#!/usr/bin/env python3
"""Valide hors ligne la politique de confiance PKI de l'ADR (roadmap-vault-pki, P1).

Lit un seul petit JSON (schéma fermé ``vault-pki-trust/v1``) : booléens de
gouvernance, TTL en jours, liste d'EKU, délai CRL. Aucune clé, URL, nom d'hôte,
serial ni texte libre n'est accepté. Ne touche ni YubiKey, ni Vault, ni réseau.

stdout : ``PKI_TRUST_POLICY_OK`` (exit 0) ou ``PKI_TRUST_POLICY_REFUSED:<raison>``
(exit 1, échec fermé). Le fichier est une déclaration : elle ne prouve ni CA,
ni CRL réelles ; la validation en labo isolé reste une recette distincte.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

MAX_BYTES = 2048
SCHEMA = "vault-pki-trust/v1"
BOOLEANS = (
    "root_offline",
    "root_key_hardware_protected",
    "intermediate_in_vault",
    "name_constraints_set",
    "backup_encrypted_separate",
    "audit_enabled",
    "acl_least_privilege",
    "crl_reachable_by_validators",
)
INTS = ("root_ttl_days", "intermediate_ttl_days", "leaf_ttl_days", "crl_next_update_hours")
KEYS = frozenset(("schema", "eku") + BOOLEANS + INTS)
ALLOWED_EKU = frozenset({"clientAuth", "emailProtection", "codeSigning"})
MAX_LEAF_DAYS = 398
MAX_CRL_HOURS = 168


def evaluate(data) -> str:
    if not isinstance(data, dict) or set(data) != KEYS:
        return "UNEXPECTED_OR_MISSING_KEYS"
    if data["schema"] != SCHEMA:
        return "BAD_SCHEMA"
    for name in BOOLEANS:
        if type(data[name]) is not bool:
            return f"NOT_BOOLEAN:{name}"
    for name in INTS:
        if type(data[name]) is not int or data[name] <= 0:
            return f"NOT_POSITIVE_INT:{name}"
    eku = data["eku"]
    if (not isinstance(eku, list) or not eku
            or any(type(e) is not str for e in eku) or len(set(eku)) != len(eku)):
        return "BAD_EKU"
    if "clientAuth" not in eku:
        return "EKU_CLIENTAUTH_MISSING"
    if not set(eku) <= ALLOWED_EKU:
        return "EKU_NOT_ALLOWED"
    for name in BOOLEANS:
        if not data[name]:
            return f"REQUIREMENT_FALSE:{name}"
    if not (data["leaf_ttl_days"] < data["intermediate_ttl_days"] < data["root_ttl_days"]):
        return "TTL_ORDER"
    if data["leaf_ttl_days"] > MAX_LEAF_DAYS:
        return "LEAF_TTL_TOO_LONG"
    if data["crl_next_update_hours"] > MAX_CRL_HOURS:
        return "CRL_TOO_STALE"
    return "OK"


def unique_object(pairs: list[tuple[str, object]]) -> dict:
    """Refuser les champs répétés, sans exposer leur nom ni leur valeur."""
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("DUPLICATE_FIELD")
        result[key] = value
    return result


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("PKI_TRUST_POLICY_REFUSED:USAGE")
        return 1
    path = Path(argv[1])
    try:
        if path.stat().st_size > MAX_BYTES:
            print("PKI_TRUST_POLICY_REFUSED:TOO_LARGE")
            return 1
        data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
    except (OSError, ValueError):
        print("PKI_TRUST_POLICY_REFUSED:UNREADABLE")
        return 1
    reason = evaluate(data)
    if reason != "OK":
        print(f"PKI_TRUST_POLICY_REFUSED:{reason}")
        return 1
    print("PKI_TRUST_POLICY_OK")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
