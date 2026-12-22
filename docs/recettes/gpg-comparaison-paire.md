# Réception P0 — comparaison GPG de la paire

## Item

[Roadmap GPG](../workstation-yubikey-gpg-vault-roadmap.md) : comparer le résultat
avec chacune des deux clés, une à la fois, sans transfert de sous-clé.

## Préconditions

Responsable : propriétaire sur Workstation.
Déclencheur : revue de la Draft au SHA testé et accord explicite de lecture
GPG/matériel. Une carte attendue branchée à la fois, identité contrôlée
localement ; aucune signature/déchiffrement concurrent. `--check` peut démarrer
scdaemon ; ce n'est pas le mode hôte `--readonly`. Aucun PIN ni mutation.
Préparer deux fichiers privés distincts, sans écraser une capture existante.

## Commandes

Après contrôle de l'identité et de l'exclusivité de chaque carte, capturer
localement le diagnostic avec l'outil habituel dans chaque fichier privé :

```bash
bash scripts/workstation/diagnose-gpg-smartcard.sh --check
# Une capture pour la principale, puis une pour le secours, jamais simultanément.
just yubikey-gpg-pair-compare "$CAPTURE_PRINCIPALE" "$CAPTURE_SECOURS"
```

Ne pas publier les sorties brutes, même les lignes de verdict ; seuls les
statuts finaux relus et expurgés sont partageables.

## Critères d'acceptation

Une seule ligne exacte de détection positive par capture, aucun verdict
contraire, mêmes verdicts des deux côtés : GPG_CARD_PAIR_CONSISTENT, code 0.
Absence, contradiction et duplicata doivent bloquer. Une concordance ne
prouve ni la présence de sous-clés sur carte, ni signature, déchiffrement,
restauration ou interchangeabilité des inscriptions FIDO2.

## Reçu

NOT_RUN : cartes et GnuPG réels non disponibles sur devbox.
À compléter : SHA, date, responsable, statuts expurgés et limites ; aucune
identité de carte dans le reçu public.
