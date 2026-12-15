# Nabla YubiKey: offline-first. Explicit hardware actions live elsewhere.
set shell := ["bash", "-euo", "pipefail", "-c"]

import 'compose.just'

default:
    @just --list

# Real serials from the operator's environment must not leak into hermetic fixtures.
test:
    python3 -m py_compile scripts/workstation/*.py tests/*.py
    env -u YUBIKEY_PRIMARY_SERIAL -u YUBIKEY_BACKUP_SERIAL python3 -m unittest discover -s tests -p 'test_*.py' -q

# Verbose output only when investigating a failing case.
test-verbose:
    python3 -m py_compile scripts/workstation/*.py tests/*.py
    env -u YUBIKEY_PRIMARY_SERIAL -u YUBIKEY_BACKUP_SERIAL python3 -m unittest discover -s tests -p 'test_*.py' -v

# Hermetic tests, then every read-only probe; never writes to a YubiKey.
check: test dependencies-readonly ssh-fido2-readonly applets-readonly keepassxc-readonly

# Offline schema comparison only. Never executes Compose scripts or probes.
# Override COMPOSE_ROOT in your shell if the repositories are not siblings.
compose-contract:
    python3 scripts/ops/compare-compose-contracts.py --compose-root "${COMPOSE_ROOT:-../nabla-compose}" --assert-field-parity

# Requires two independently curated, non-sensitive fixture files.
# Never runs probes; prints only field names and fixed diagnostic codes.
fixture-contract:
    python3 scripts/ops/compare-probe-fixtures.py --compose-fixtures "${COMPOSE_PROBE_FIXTURES:?COMPOSE_PROBE_FIXTURES is required}" --yubikey-fixtures "${YUBIKEY_PROBE_FIXTURES:?YUBIKEY_PROBE_FIXTURES is required}" --assert-fixture-parity

# Opt-in hermetic tests against a trusted sibling Compose checkout.
# No real probe or subprocess is executed; absent source is a hard failure.
parity-tests:
    test -f "${COMPOSE_ROOT:-../nabla-compose}/scripts/workstation/inspect-yubikey-dependencies-readonly.py"
    python3 -m unittest discover -s tests -p 'test_compose_runtime_parity.py' -v

dependencies-readonly:
    python3 scripts/workstation/inspect-yubikey-dependencies-readonly.py

# Matrice de prérequis OS à proposer à ansible-workstation (PATH seulement, aucune installation).
os-prerequisites-proposal:
    python3 scripts/workstation/propose-os-prerequisites.py

# Évalue une attestation expurgée (booléens + date) de la sauvegarde indépendante ; hors ligne, sans secret.
recovery-backup-attestation file:
    python3 scripts/workstation/verify-recovery-backup-attestation.py {{file}}

# Valide hors ligne la déclaration de confiance PKI (ADR P1) ; aucune écriture matérielle.
pki-trust-policy file:
    python3 scripts/workstation/validate-pki-trust-policy.py {{file}}

# Vérifie hors ligne CSR -> certificat -> CA (P2 roadmap-vault-pki), PEM publics uniquement.
pki-csr-chain csr cert ca:
    python3 scripts/workstation/verify-piv-csr-cert-chain.py {{csr}} {{cert}} {{ca}}

# Vérifie hors ligne le runbook de reprise PKI (P4 roadmap-vault-pki).
pki-recovery-runbook:
    python3 scripts/workstation/verify-pki-recovery-runbook.py

# Alerte J-60/J-30/J-7 et refus après révocation (P3 roadmap-vault-pki) ; PEM publics, CA+CRL optionnels.
pki-cert-lifecycle cert *extra:
    python3 scripts/workstation/check-piv-cert-lifecycle.py {{cert}} {{extra}}

# Construit une entrée de catalogue de conformité expurgée (sans identité de carte) ; hors ligne, sans secret.
compliance-catalog-entry file:
    python3 scripts/workstation/build-compliance-catalog-entry.py {{file}}

# Inventaire PIV 9A/9C/9D/9E et 82-95 en lecture seule (une YubiKey branchée, aucune donnée d'identité).
piv-slots-readonly serial:
    python3 scripts/workstation/inspect-yubikey-piv-slots-readonly.py --serial {{serial}}

ssh-fido2-readonly:
    python3 scripts/workstation/inspect-ssh-fido2-readonly.py

applets-readonly:
    python3 scripts/workstation/inspect-yubikey-applets-readonly.py

keepassxc-readonly:
    python3 scripts/workstation/inspect-keepassxc-readonly.py
