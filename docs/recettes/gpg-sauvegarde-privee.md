# Réception — sauvegarde GPG privée et restauration contrôlée

## Item

P0 — Réaliser une sauvegarde privée hors ligne de GPG et une restauration
contrôlée avant tout `keytocard` ; [roadmap GPG](../workstation-yubikey-gpg-vault-roadmap.md).
L'attestation générique de récupération n'inventorie pas les clés GPG.

## Préconditions

Responsable : propriétaire sur Workstation et mainteneur des sauvegardes.
Déclencheur : revue de la Draft puis accord distinct pour sauvegarde privée
et restauration isolée. Identités réelles confirmées localement selon la
[fiche destinataires](gpg-identites-destinataires.md), supports indépendants
et phrase de secours accessibles sans NAS ni carte à restaurer.
Aucun export ni lecture de secret sur la devbox ; aucun secret dans Git.

## Commandes

Après autorisation, suivre uniquement l'étape « Sauvegarde testée » du
[runbook existant](../runbooks/openpgp-sous-cle.md), en adaptant les identités
à l'inventaire privé : la clé de pass n'est pas nécessairement celle de Git.
Ne pas poursuivre vers les étapes d'écriture de carte. La restauration doit
utiliser un trousseau isolé et ne jamais remplacer le trousseau actif.
Après réception réelle, évaluer seulement la déclaration expurgée :

```bash
just recovery-backup-attestation "$ATTESTATION_JSON"
```

Le fichier ne contient que les six booléens et la date ISO documentés dans
le [validateur](../../scripts/workstation/verify-recovery-backup-attestation.py).
Aucune archive, empreinte personnelle ni phrase secrète n'y figure.

## Critères d'acceptation

Restauration depuis un support indépendant et opération de déchiffrement
attestées pour chaque identité requise, sans dépendre de la carte originale.
Une référence carte ou un talon GPG ne suffit pas ; aucune exportabilité
inférée d'une clé déjà sur carte. Original et secours conservés inchangés.
Le verdict d'attestation valide une déclaration humaine, pas le contenu
cryptographique de la sauvegarde ni une réception PostgreSQL.

## Reçu

- Statut : **NOT_RUN**, secrets et supports privés hors périmètre devbox.
- Date UTC, SHA exact et responsable : à renseigner après accords.
- Sauvegarde/restauration de chaque identité et limites : reçu privé séparé.
- Verdict expurgé, code de sortie et absence de dépendance carte : à renseigner.
- Aucun `keytocard`, rotation, suppression ou mutation autorisé par ce reçu.
