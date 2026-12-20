# Réception — 3 — récupération age/SOPS

## Item

P0 — 3 — récupération age/SOPS. [Roadmap active](../roadmap.md) et
[trace de la passe](../runbooks/20261220-openclaw-roadmap-pass.md).
Statut de réception : **NOT_RUN** ; fiche préparée hors ligne, pas de preuve matérielle.

## Préconditions

Deux supports réellement indépendants, secrets disponibles uniquement au titulaire et accord explicite pour une restauration isolée. Aucun accès au secret ni à son contenu par la passe coder. Aucune copie vers un emplacement de production.

Responsable : Propriétaire sur Workstation.
Déclencheur : revue de la PR Draft puis accord explicite pour la réception
concernée. Cette fiche n'accorde aucune mutation ni accès supplémentaire.

## Commandes

Exécuter la restauration isolée depuis chacun des deux supports selon le
[runbook de récupération age/SOPS](../runbooks/sops-age-usb-disaster-recovery.md),
après validation privée des chemins et de l'identité attendue. Ne pas
reprendre les étapes de restauration de production ou de recréation USB.
Après les observations réelles, fournir localement l'attestation expurgée
(six booléens et `checked_on`, sans chemin ni secret) :

```bash
just recovery-backup-attestation "$ATTESTATION_JSON"
```
Le schéma exact est défini dans
[le validateur](../../scripts/workstation/verify-recovery-backup-attestation.py).
Voir aussi le [runbook de reprise PKI](../runbooks/pki-recovery-vault-yubikey.md).

## Critères d'acceptation

Chaque support permet une restauration isolée ; la phrase de récupération reste accessible sans NAS ni clé sauvegardée. `RECOVERY_BACKUP_INDEPENDENT_ATTESTED` valide seulement la déclaration humaine, jamais à lui seul la restauration physique.

## Reçu

- Statut : NOT_RUN (devbox sans accès matériel/hôte autorisé ; dépendances
  externes non disponibles dans cette passe).
- Date UTC, SHA exact du dépôt et éventuel SHA externe : non renseignés.
- Accord et responsable d'exécution : à renseigner avant la réception.
- Commandes réellement exécutées, codes de sortie et statuts expurgés : à renseigner.
- Portée, limites et volets non exécutés : à renseigner, jamais de PASS implicite.
- Aucun secret, série, empreinte personnelle, chemin privé ou sortie brute dans Git.
