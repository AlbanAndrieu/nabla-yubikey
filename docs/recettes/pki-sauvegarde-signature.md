# Réception — sauvegardes PKI et signature hors ligne

## Item

P1 — Concevoir des sauvegardes chiffrées et un test de signature hors ligne.
Réutiliser le [runbook de reprise](../runbooks/pki-recovery-vault-yubikey.md)
et la [réception P4](pki-p4-reprise.md), pas de nouvel outil de backup.

## Préconditions

Responsable : propriétaire et mainteneur PKI/sauvegardes.
Déclencheur : revue de la Draft, restauration isolée et signature déjà
réalisées sous autorisation distincte. Ici, seuls attestation expurgée,
message de test, signature et clé publique approuvés sont lus.
Supports indépendants, déchiffrement sans dépendre de Vault restauré,
procédure privée de récupération vérifiée ; aucun secret dans le dépôt.

## Commandes

```bash
just recovery-backup-attestation "$ATTESTATION_PKI"
just pki-recovery-runbook
# Signature RSA/ECDSA SHA-256 de labo déjà fournie ; aucune signature créée :
openssl dgst -sha256 -verify "$PUBLIC_TEST_KEY" -signature "$TEST_SIGNATURE" "$TEST_MESSAGE"
```

Le schéma d'attestation existant contrôle seulement une déclaration ; il ne
prouve pas la restauration. La vérification OpenSSL exige le format et
l'algorithme déclarés, pas de tentative automatique avec une clé privée.

## Critères d'acceptation

Deux copies chiffrées sur supports indépendants et restauration isolée
attestée, clé publique restaurée reliée à sa provenance, signature de test
valide ; le même message modifié doit être refusé. Une signature ancienne
sans preuve de restauration n'atteste pas la reprise. Aucun export de clé
non exportable, changement de PIN ou remplacement du slot 9A.

## Reçu

- NOT_RUN : sauvegardes privées, restauration et signature réelles absentes.
- SHA, date UTC, accords, responsable et codes de résultat : à renseigner.
- Preuves publiques expurgées uniquement ; aucune clé, chemin ou empreinte.
- Les tests hermétiques du validateur/runbook ne valent pas signature réelle.
