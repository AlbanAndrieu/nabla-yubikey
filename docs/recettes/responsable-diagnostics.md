# Réception — Maintenir un seul owner pour les diagnostics OTP2,

## Item

P0 — Maintenir un seul owner pour les diagnostics OTP2,. [Roadmap active](../roadmap.md) et
[trace de la passe](../runbooks/20261220-openclaw-roadmap-pass.md).
Statut de réception : **NOT_RUN** ; fiche préparée hors ligne, pas de preuve matérielle.

## Préconditions

Revue dans le dépôt Ansible par son mainteneur (hors périmètre coder). Aucun accès matériel nécessaire pour cette revue ; aucun lancement de playbook ni installation.

Responsable : Mainteneur ansible-workstation.
Déclencheur : revue de la PR Draft puis accord explicite pour la réception
concernée. Cette fiche n'accorde aucune mutation ni accès supplémentaire.

## Commandes

Dans le checkout Ansible déjà approuvé, effectuer une recherche statique :

```bash
git grep -n -E 'ykman|gpg --card-status|pcsc_scan|inspect-yubikey|diagnose-yubikey' -- .
```
Lire chaque résultat : appels délégués au dépôt dédié ou doublons réels.
Aucun résultat ne suffit à prouver une intégration exécutée ; compléter la
revue des rôles et recettes actifs. Ne pas publier les lignes privées.
Contrat : [roadmap Workstation](../roadmap-workstation-yubikey.md).

## Critères d'acceptation

Le mainteneur confirme un seul responsable du code de diagnostic matériel : nabla-yubikey. Les éventuels doublons sont tracés dans Ansible sans exécution ni transfert de secret. L’adoption opérationnelle reste distincte de cette revue statique.

## Reçu

- Statut : NOT_RUN (devbox sans accès matériel/hôte autorisé ; dépendances
  externes non disponibles dans cette passe).
- Date UTC, SHA exact du dépôt et éventuel SHA externe : non renseignés.
- Accord et responsable d'exécution : à renseigner avant la réception.
- Commandes réellement exécutées, codes de sortie et statuts expurgés : à renseigner.
- Portée, limites et volets non exécutés : à renseigner, jamais de PASS implicite.
- Aucun secret, série, empreinte personnelle, chemin privé ou sortie brute dans Git.
