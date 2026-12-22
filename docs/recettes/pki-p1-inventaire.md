# Recette — Inventaire YubiKey PKI PIV

## Item
ADR de confiance PKI : Root CA hors ligne, CA intermédiaire Vault, politiques de noms/EKU, rôles de signature, TTL, endpoints CA/CRL, sauvegarde/reprise, ACL et audit.

## Préconditions
- YubiKey primaire et secondaire avec clés privées disponibles
- Accès en labo isolé (hors réseau prod)
- HashiCorp Vault installé et configuré
- Comprend les concepts de PKI et X.509 certifiats

## Commandes
```bash
# Initialisation de la CA
just pki-crl-init

# Générations de clé
just pki-generate-key --slot 9A --type private

# Création CSR
just pki-csr-chain

# Signature du certificat
just pki-sign

# Revocation et audit
just pki-revoke

# Test de revocation CRL
curl -v "https://vault.yubikey.com/crl"
```

## Critères d'acceptation
- ADR documenté avec tous les paramètres (Root CA, CA intermédiaire, EKU, rôles)
- CA et CRL validées en labo isolé
- Tests de signature et de révocation réussis
- Sauvegarde/reprise documentée

## Reçu
Notre à faire.
