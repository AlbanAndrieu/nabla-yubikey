# Réception — signature Git, Git-crypt et PostgreSQL

## Item

P0 — Confirmer signature Git, ouverture Git-crypt depuis une copie et
restauration PostgreSQL isolée ; [roadmap GPG](../workstation-yubikey-gpg-vault-roadmap.md).
Les tests Docker simulés ne démontrent ni signature ni récupération privée.

## Préconditions

Responsable : propriétaire et mainteneur sauvegardes sur Workstation.
Déclencheur : revue de la Draft puis accords distincts pour signature,
déchiffrement et restauration privée, après la [sauvegarde GPG](gpg-sauvegarde-privee.md).
Copies jetables revues, aucune base réelle en cible et aucun changement de
configuration Git par l'agent. Définir les identités uniquement en privé.

## Commandes

Dans une copie Git jetable, avec identité/signature déjà configurées par
le propriétaire, après accord explicite :

```bash
git commit -S --allow-empty -m 'test: réception locale de signature'
git verify-commit HEAD
```

Dans une copie Git-crypt distincte et seulement après accord de déchiffrement :

```bash
git-crypt unlock
```

Ne jamais publier ni pousser les copies déchiffrées. Pour PostgreSQL, suivre
le plan privé du mainteneur (destinataire vérifié, instance isolée, aucune
connexion vers production). Le test synthétique existant
`verify-postgres-fixture-recovery.sh` utilise Docker local et des données
inventées : il ne remplace pas cette restauration et n'est pas exécuté ici.

## Critères d'acceptation

Signature créée et vérifiée avec l'identité attendue localement, ouverture
Git-crypt attestée, sauvegarde PostgreSQL réellement déchiffrée et restaurée
dans la cible isolée, contenu métier contrôlé par son mainteneur.
Trois résultats séparés ; aucun succès déduit du seul code retour d'un test
synthétique. Original et sauvegardes conservés, aucun transfert vers carte.

## Reçu

- Statut : **NOT_RUN**, dépôts privés, clés et sauvegardes absents de la devbox.
- Date UTC, SHA exact, accords et responsable : à renseigner.
- Signature, ouverture Git-crypt, restauration PostgreSQL : statuts distincts.
- Commandes réellement exécutées, codes et limites : reçu expurgé uniquement.
- Identités, données déchiffrées et sorties privées restent hors Git.
