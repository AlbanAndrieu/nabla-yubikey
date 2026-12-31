# Réception — CA intermédiaire Vault/OpenBao isolée

## Item

P1 — Intermédiaire séparée sans dépendance circulaire au déverrouillage.
[ADR](../adr/adr-vault-pki-trust-20261214.md) et
[reprise](../runbooks/pki-recovery-vault-yubikey.md) existants ; infrastructure
et déploiement relèvent de nabla-compose, pas du client YubiKey.

## Préconditions

Responsable : mainteneurs PKI/Compose et propriétaire pour les secrets.
Déclencheur : labo isolé approuvé et artefacts publics disponibles, après
revue de la Draft. Ne pas lancer Vault, unseal, signature ou import ici.
Conserver une récupération hors Vault et hors NAS : l'accès aux parts de
reprise, aux sauvegardes et à leur phrase de passe ne doit dépendre ni du
Vault à restaurer ni d'un certificat délivré uniquement par ce Vault.

## Commandes

Contrôles client sur déclaration expurgée et certificats publics fournis :

```bash
just pki-trust-policy "$DECLARATION_PKI"
openssl verify -x509_strict -CAfile "$ROOT_CA_PUBLIC" "$INTERMEDIATE_CA_PUBLIC"
just pki-csr-chain "$CSR_PUBLIC" "$CERT_PUBLIC" "$ISSUING_CHAIN_PUBLIC"
just pki-recovery-runbook
```

La chaîne émettrice PEM approuvée contient l'intermédiaire et la racine de
confiance nécessaires à la vérification ; aucune clé privée.
Rejouer les critères de la [réception P1](pki-p1-confiance.md).

## Critères d'acceptation

Intermédiaire dédiée, pathlen:0, noms/EKU/TTL bornés, droits minimaux et audit.
Reprise isolée attestée alors que Vault est indisponible, sans utiliser ses
propres secrets pour le déverrouiller. Accès aux sauvegardes et CRL indépendant.
La réussite du validateur de déclaration ne prouve pas ces faits runtime.
Pas de remplacement du slot 9A ni de modification des magasins de confiance.

## Reçu

- NOT_RUN : service Vault/OpenBao, secrets et labo inaccessibles depuis devbox.
- Date UTC, SHA du client et de l'infrastructure, responsables et accords :
  à renseigner après réception indépendante.
- Résultats expurgés de chaîne, refus et reprise ; aucun jeton ni chemin privé.
- Implémentation serveur à recevoir dans nabla-compose sous tâche autorisée.
