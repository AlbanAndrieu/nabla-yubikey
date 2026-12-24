# Réception P0 — sauvegarde et restauration privées GPG

## Item

[Roadmap GPG](../workstation-yubikey-gpg-vault-roadmap.md) : sauvegarde privée
hors ligne et restauration contrôlée avant tout transfert de sous-clé.

## Préconditions

Responsable : propriétaire, seul habilité aux secrets et à la restauration.
Déclencheur : revue au SHA testé, choix de supports indépendants et accord
explicite de sauvegarde/restauration. Coder n'accède à aucun trousseau privé,
export ou sauvegarde chiffrée. Préserver les sauvegardes préexistantes.
La preuve doit couvrir les clés GPG concernées, pas seulement age/SOPS.

## Commandes

L'opérateur revoit la section « Sauvegarde testée » du
[runbook existant](../runbooks/openpgp-sous-cle.md) dans son environnement
privé. Aucun export, restauration ou transfert n'est lancé par cette fiche.
Après les restaurations réellement observées, valider une déclaration
sans secret selon la [fiche indépendante](sauvegarde-independante.md) :

```bash
just recovery-backup-attestation "$ATTESTATION_JSON"
```

Ne pas fabriquer une déclaration positive à partir des tests. Ne pas
passer aux étapes carte du runbook : elles exigent une décision distincte.

## Critères d'acceptation

Restaurations dans un environnement isolé, supports indépendants accessibles
sans la clé sauvegardée et sans NAS, moyen de récupération indépendant.
Noter la portée GPG séparément : une attestation JSON valide n'est pas
une preuve cryptographique et ne valide pas elle-même une restauration.
Le trousseau principal et les cartes restent inchangés.

## Reçu

NOT_RUN : secrets, supports et restauration privée réservés au propriétaire.
À compléter : SHA, date, responsable, portée GPG, supports indépendants et
résultats expurgés. Aucun export, identifiant personnel ni secret dans la PR.
