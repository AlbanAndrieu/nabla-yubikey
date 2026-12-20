# Réception — sauvegarde indépendante des artefacts

## Item

P1 — Définir sauvegarde indépendante des artefacts de récupération sensibles.
[Roadmap Workstation](../roadmap-workstation-yubikey.md).
Le validateur ne doit pas transformer une date numérique JSON en preuve datée.

## Préconditions

Responsable : propriétaire sur Workstation, mainteneur Ansible pour Restic.
Déclencheur : revue de la Draft puis accord de restauration isolée ; supports
indépendants et phrase de récupération accessibles sans NAS ni clé sauvegardée.
Aucun secret dans le fichier de déclaration. Aucun accès matériel par coder.

## Commandes

Exécuter les restaurations selon la [fiche lot 3](lot-3-recuperation-age-sops.md).
Puis, avec un fichier local ne contenant que les six booléens documentés
par le [validateur](../../scripts/workstation/verify-recovery-backup-attestation.py)
et `checked_on` au format chaîne `AAAA-MM-JJ` :

```bash
just recovery-backup-attestation "$ATTESTATION_JSON"
```

Ne pas fabriquer les booléens à partir d'un test hors ligne. Aucun lancement
Restic, déchiffrement ou export de clé automatique dans cette fiche.

## Critères d'acceptation

Deux supports indépendants restaurés et accès autonome à la phrase de secours.
`RECOVERY_BACKUP_INDEPENDENT_ATTESTED` valide uniquement la déclaration ;
la preuve de restauration reste humaine. Dates compactes, par semaine ou
numériques refusées ; date absente, future ou périmée bloquante.

## Reçu

- Statut : NOT_RUN, supports et secrets hors devbox.
- Date UTC, SHA exact et responsable : à renseigner après accord.
- Restauration depuis chaque support et limites : à renseigner séparément.
- Résultat expurgé du validateur : non reçu ; jamais de sortie brute ou secret.
