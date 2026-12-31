# Réception — conception de racine hors ligne

## Item

P1 — Nouvelle CA racine hors ligne avec profondeur compatible.
[ADR](../adr/adr-vault-pki-trust-20261214.md) : une intermédiaire seulement,
racine pathlen:1, intermédiaire pathlen:0. Conception réalisée ; émission,
restauration et adoption réelles NOT_RUN.

## Préconditions

Responsable : propriétaire et mainteneur PKI.
Déclencheur : revue de la Draft et mise à disposition des seuls certificats
publics d'un labo isolé approuvé. Aucune création de clé ni signature ici.
Ne pas exporter de clé, lire le HOME ni changer le slot historique 9A.

## Commandes

```bash
openssl x509 -in "$ROOT_CA_PUBLIC" -noout -ext basicConstraints,keyUsage
openssl x509 -in "$INTERMEDIATE_CA_PUBLIC" -noout -ext basicConstraints,keyUsage
openssl verify -x509_strict -CAfile "$ROOT_CA_PUBLIC" "$INTERMEDIATE_CA_PUBLIC"
```

Ces commandes lisent uniquement des fichiers publics déjà approuvés.
Compléter les contrôles de la [réception P1](pki-p1-confiance.md), notamment
chaîne feuille et CRL. Conserver les sorties nominatives privées.

## Critères d'acceptation

CA:TRUE critique, pathlen:1 sur racine et pathlen:0 sur intermédiaire,
keyCertSign/cRLSign et chaîne valide ; feuilles CA:FALSE, usages/noms/TTL
conformes. Rotation et révocation reçues avant toute adoption de confiance.
La sauvegarde restaurable et la disponibilité des validateurs sont séparées.
Le certificat historique expiré n'est jamais réinstallé comme solution.

## Reçu

- NOT_RUN : certificats et labo isolé absents de la devbox.
- SHA, date UTC, accords et responsable : à renseigner après réception.
- Reçu expurgé par critère ; aucun chemin privé ni empreinte publiée.
- Tests de conception hors ligne distincts, aucune émission ou carte déduite.
