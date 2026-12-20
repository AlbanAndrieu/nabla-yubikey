# Réception — 8 — intégration dans Compose

## Item

P2 — 8 — intégration dans Compose. [Roadmap active](../roadmap.md) et
[trace de la passe](../runbooks/20261220-openclaw-roadmap-pass.md).
Statut de réception : **NOT_RUN** ; fiche préparée hors ligne, pas de preuve matérielle.

## Préconditions

Checkout local revu et révision exacte fournis par le mainteneur ; aucun téléchargement ni submodule automatique. Le consommateur actuel doit être choisi séparément de l’ancienne copie supprimée lors du cutover.

Responsable : Mainteneur Compose.
Déclencheur : revue de la PR Draft puis accord explicite pour la réception
concernée. Cette fiche n'accorde aucune mutation ni accès supplémentaire.

## Commandes

```bash
COMPOSE_ROOT="$COMPOSE_REVIEWED_ROOT" just compose-contract
# Seulement si le checkout contient la source historique attendue :
COMPOSE_ROOT="$COMPOSE_REVIEWED_ROOT" just parity-tests
```
`COMPOSE_REVIEWED_ROOT` désigne un checkout approuvé. Sans la source attendue,
conserver NOT_RUN plutôt que reconstituer artificiellement un succès.
Voir le [contrat statique](../../scripts/ops/compare-compose-contracts.py).

## Critères d'acceptation

`SCHEMA_MATCH` prouve les champs statiques seulement. Les tests de parité utilisent des données simulées ; `runtime_parity_verified=false` reste vrai comme limite. Aucun accord sur le consommateur actuel ni déploiement n’est déduit de ce résultat.

## Reçu

- Statut : NOT_RUN (devbox sans accès matériel/hôte autorisé ; dépendances
  externes non disponibles dans cette passe).
- Date UTC, SHA exact du dépôt et éventuel SHA externe : non renseignés.
- Accord et responsable d'exécution : à renseigner avant la réception.
- Commandes réellement exécutées, codes de sortie et statuts expurgés : à renseigner.
- Portée, limites et volets non exécutés : à renseigner, jamais de PASS implicite.
- Aucun secret, série, empreinte personnelle, chemin privé ou sortie brute dans Git.
