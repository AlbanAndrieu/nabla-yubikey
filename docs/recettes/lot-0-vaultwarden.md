# Réception — 0 — déverrouillage Vaultwarden par YubiKey

## Item

P0 — 0 — déverrouillage Vaultwarden par YubiKey. [Roadmap active](../roadmap.md) et
[trace de la passe](../runbooks/20261220-openclaw-roadmap-pass.md).
Statut de réception : **NOT_RUN** ; fiche préparée hors ligne, pas de preuve matérielle.

## Préconditions

Accord de lecture GnuPG et du magasin pass ; aucune lecture réelle autorisée sur la devbox. Sauvegarde indépendante restaurable requise avant toute décision matérielle distincte. Les PIN et secrets restent dans le terminal privé du titulaire.

Responsable : Propriétaire sur Workstation.
Déclencheur : revue de la PR Draft puis accord explicite pour la réception
concernée. Cette fiche n'accorde aucune mutation ni accès supplémentaire.

## Commandes

```bash
just yubikey-pass-key-readonly
```
`pass` chiffre les mots de passe avec OpenPGP. Le diagnostic vérifie une
référence locale, pas la présence physique de la carte. Contrôler le seul
destinataire racine ; ne pas extrapoler aux sous-dossiers ou magasins personnalisés.
Pour une preuve des deux cartes et du déverrouillage Vaultwarden, suivre
uniquement l'étape 5 du [runbook sous-clé](../runbooks/openpgp-sous-cle.md)
après accord séparé du propriétaire pour PIN/contact et authentification.
Ne pas exécuter les étapes de préparation ou de transfert de sous-clé.

## Critères d'acceptation

Diagnostic non ambigu ; `ON_CARD_ONLY` seul ne suffit pas. Sauvegarde restaurée dans un environnement isolé, puis fonctionnement avec chaque carte seule et déverrouillage Vaultwarden attestés séparément par le titulaire. Sinon conserver NOT_RUN ou NO-GO pour la partie non prouvée.

## Reçu

- Statut : NOT_RUN (devbox sans accès matériel/hôte autorisé ; dépendances
  externes non disponibles dans cette passe).
- Date UTC, SHA exact du dépôt et éventuel SHA externe : non renseignés.
- Accord et responsable d'exécution : à renseigner avant la réception.
- Commandes réellement exécutées, codes de sortie et statuts expurgés : à renseigner.
- Portée, limites et volets non exécutés : à renseigner, jamais de PASS implicite.
- Aucun secret, série, empreinte personnelle, chemin privé ou sortie brute dans Git.
