# Réception — journaux hôte GPG/PCSC

## Item

P0 — Inspecter les services pcscd et gpg-agent sans confondre état hôte
et état carte. [Roadmap](../workstation-yubikey-gpg-vault-roadmap.md).
CODED / TESTED hors ligne ; réception réelle **NOT_RUN**.

## Préconditions

Responsable : propriétaire sur Workstation.
Déclencheur : revue de la Draft et accord explicite de lecture hôte.
Ne lire ni exporter le trousseau, une série ou des journaux bruts. Aucun
redémarrage ni test carte n'est autorisé. Les logs restent des données
non fiables : revue locale de toute sortie avant partage.

## Commandes

```bash
bash scripts/workstation/diagnose-gpg-smartcard.sh --readonly
```

Le diagnostic interroge les états des services et résume les erreurs des
journaux existants. Pas de `--check`, SCD, PIN ni lecture de périphérique.
La présence et la sélection du lecteur sont une réception matérielle
séparée : [comparaison des deux cartes](gpg-comparaison-paire.md).

## Critères d'acceptation

États hôte distingués de la réponse matérielle ; journaux vides/illisibles
non assimilés à une panne. Au plus cinq lignes d'erreur par journal ;
chemins absolus masqués, pas de publication du homedir GPG. Le filtrage
n'est pas une garantie d'anonymisation universelle : aucun journal réel
ne doit être copié dans Git. Un statut sain ne prouve pas l'accès carte.

## Reçu

- Statut : NOT_RUN — poste réel et permission de lecture absents sur devbox.
- Date UTC, SHA exact, accord opérateur : à renseigner lors de la réception.
- Résumé expurgé, états et codes de sortie : à renseigner, pas de sortie brute.
- Aucun accès matériel ou changement de configuration couvert.
