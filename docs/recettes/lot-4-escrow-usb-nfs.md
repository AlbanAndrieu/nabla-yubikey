# Réception — 4 — escrow USB/NFS

## Item

P0 — 4 — escrow USB/NFS. [Roadmap active](../roadmap.md) et
[trace de la passe](../runbooks/20261220-openclaw-roadmap-pass.md).
Statut de réception : **NOT_RUN** ; fiche préparée hors ligne, pas de preuve matérielle.

## Préconditions

Accord de lecture du support identifié et du montage attendu. L’identité privée ne doit pas être affichée. Si LUKS est verrouillé, arrêter : le déverrouillage appartient au propriétaire, hors de cette fiche.

Responsable : Propriétaire sur Workstation et mainteneur Compose pour le serveur.
Déclencheur : revue de la PR Draft puis accord explicite pour la réception
concernée. Cette fiche n'accorde aucune mutation ni accès supplémentaire.

## Commandes

```bash
just yubikey-escrow-usb-status
# Seulement si le support approuvé est déjà accessible :
just yubikey-escrow-usb-identity-check
```
Le mainteneur Compose vérifie séparément permissions et export serveur
selon le contrat de son dépôt. Voir les limites NFS dans le
[runbook de récupération](../runbooks/sops-age-usb-disaster-recovery.md).
La restauration isolée dépend de la [fiche lot 3](lot-3-recuperation-age-sops.md) ;
aucune copie NFS, correction d'ACL ou écriture USB implicite.

## Critères d'acceptation

Support attendu accessible, métadonnées cohérentes, permissions effectives validées côté serveur et aucune lecture par un tiers non autorisé. Des copies identiques ne prouvent pas leur restauration ; garder cette preuve distincte.

## Reçu

- Statut : NOT_RUN (devbox sans accès matériel/hôte autorisé ; dépendances
  externes non disponibles dans cette passe).
- Date UTC, SHA exact du dépôt et éventuel SHA externe : non renseignés.
- Accord et responsable d'exécution : à renseigner avant la réception.
- Commandes réellement exécutées, codes de sortie et statuts expurgés : à renseigner.
- Portée, limites et volets non exécutés : à renseigner, jamais de PASS implicite.
- Aucun secret, série, empreinte personnelle, chemin privé ou sortie brute dans Git.
