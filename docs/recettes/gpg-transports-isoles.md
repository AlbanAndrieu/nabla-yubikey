# Réception P0 — transports GPG isolés

## Item

[Roadmap GPG](../workstation-yubikey-gpg-vault-roadmap.md) : tester une seule
variable après sauvegarde de scdaemon.conf, sans modifier le profil principal.

## Préconditions

Responsable : propriétaire sur Workstation. Déclencheur : revue au SHA testé
et accord explicite de lecture matérielle. Contrôler localement l'identité de
la seule carte attendue, aucune opération GPG concurrente. Préserver toute
sauvegarde existante ; ne pas la remplacer. Ce test utilise des profils
jetables vides, sans import ni export de clé ; il peut occuper le lecteur.
Aucune modification du fichier scdaemon.conf réel n'est autorisée ici.

## Commandes

```bash
bash scripts/workstation/compare-gpg-card-transports.sh --check
# Après accord matériel distinct :
bash scripts/workstation/compare-gpg-card-transports.sh --run
# Seulement si cet essai séparé est approuvé :
bash scripts/workstation/compare-gpg-card-transports.sh --pcsc-shared
```

Ne pas arrêter pcscd ni l'agent principal. Le script arrête uniquement ses
agents temporaires et interrompt la comparaison si leur arrêt échoue.

## Critères d'acceptation

Profils PC/SC puis CCID : seul disable-ccid varie ; pcsc-shared est un essai
séparé. L'agent temporaire précédent est arrêté avant le profil suivant.
Arrêt non confirmé : aucune seconde mesure, échec du script. Configuration
principale inchangée et profils temporaires retirés. Un retour 0 ne suffit
pas : noter chaque verdict de détection, pas seulement le code de sortie.
Pas de conclusion sur signature, déchiffrement ou présence de sous-clés.

## Reçu

NOT_RUN : cartes et pile PC/SC réelles absentes de la devbox.
À compléter : SHA, date, responsable, verdicts expurgés et limites. Ne pas
partager de série, profil personnel, sortie brute GPG ou sauvegarde privée.
