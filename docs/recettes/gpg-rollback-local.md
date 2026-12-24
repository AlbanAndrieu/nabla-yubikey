# Réception P0 — rollback GPG local

## Item

[Roadmap GPG](../workstation-yubikey-gpg-vault-roadmap.md) : retour arrière
local documenté et nouvelle lecture de gpg --card-status.

## Préconditions

Responsable : propriétaire sur Workstation. Déclencheur : revue au SHA testé
et accord explicite pour restaurer la configuration locale et rafraîchir
scdaemon. L'accord de lecture seul n'autorise pas ce rollback.
Vérifier localement que la sauvegarde préexistante correspond au bon état ;
ne jamais la remplacer. Terminer signatures, déchiffrements et clients GPG.
Carte attendue seule, identité contrôlée localement avant lecture matérielle.

## Commandes

Utiliser le chemin géré déjà livré, seulement pour une configuration qu'il
reconnaît (refus de dérive, liens symboliques et baseline incompatible) :

```bash
bash scripts/workstation/manage-gpg-pcsc-shared.sh --check
# Après décision explicite de restauration locale, jamais automatiquement :
bash scripts/workstation/manage-gpg-pcsc-shared.sh --rollback
# Après accord matériel distinct, même si le rollback était déjà en place :
bash scripts/workstation/manage-gpg-pcsc-shared.sh --verify
```

`--verify` refait gpg --card-status sans exposer sa sortie. Ne pas inventer
une nouvelle sauvegarde ou lancer une copie forcée si le préflight refuse.
Ne pas redémarrer pcscd ni tous les agents ; aucun PIN, slot ou applet modifié.

## Critères d'acceptation

Configuration restaurée octet pour octet à la baseline privée et sauvegarde
inchangée. Noter séparément rollback et lecture carte : retrouver le fichier
initial ne démontre pas le retour de l'accès OpenPGP. Un échec de détection
sous l'ancien mode reste un résultat, pas une raison de réappliquer à l'aveugle.
Les contrats hors ligne ne prouvent pas la restauration réelle du poste.

## Reçu

NOT_RUN : sauvegarde privée, configuration et carte Workstation indisponibles.
À compléter : SHA, date, responsable, statuts séparés de restauration et de
lecture matérielle ; aucun fichier de configuration ni identité publique.
