# Réception — Harmoniser les commandes de préflight YubiKey dans

## Item

P1 — Harmoniser les commandes de préflight YubiKey dans. [Roadmap active](../roadmap.md) et
[trace de la passe](../runbooks/20261220-openclaw-roadmap-pass.md).
Statut de réception : **NOT_RUN** ; fiche préparée hors ligne, pas de preuve matérielle.

## Préconditions

Accord de lecture hôte GPG/PCSC ; pas d’accord carte implicite. Ne pas publier chemins privés, identifiants ni journal brut.

Responsable : Propriétaire sur Workstation.
Déclencheur : revue de la PR Draft puis accord explicite pour la réception
concernée. Cette fiche n'accorde aucune mutation ni accès supplémentaire.

## Commandes

```bash
bash scripts/workstation/diagnose-gpg-smartcard.sh --readonly
```
Ne pas utiliser `--check`, `gpg --card-status`, `SCD` ou une sonde carte.
Ce précontrôle lit la configuration de l'hôte, pas l'état matériel.
Voir la [roadmap Workstation](../roadmap-workstation-yubikey.md).

## Critères d'acceptation

Mode readonly utilisé sans commande carte ; anomalies GPG/PCSC classées et expurgées. Aucun redémarrage, modification d’agent ni état carte sain déduit du précontrôle hôte.

## Reçu

- Statut : NOT_RUN (devbox sans accès matériel/hôte autorisé ; dépendances
  externes non disponibles dans cette passe).
- Date UTC, SHA exact du dépôt et éventuel SHA externe : non renseignés.
- Accord et responsable d'exécution : à renseigner avant la réception.
- Commandes réellement exécutées, codes de sortie et statuts expurgés : à renseigner.
- Portée, limites et volets non exécutés : à renseigner, jamais de PASS implicite.
- Aucun secret, série, empreinte personnelle, chemin privé ou sortie brute dans Git.
