# Réception P0 — journaux GPG et services

## Item

[Roadmap GPG](../workstation-yubikey-gpg-vault-roadmap.md) : inspecter
pcscd, gpg-agent et les lecteurs sans partager de données privées.

## Préconditions

Responsable : propriétaire sur Workstation. Déclencheur : revue de la Draft
au SHA testé et accord explicite de lecture hôte. Le mode `--readonly`
n'appelle ni carte ni scdaemon ; ne pas le remplacer par `--check`.
La vérification des lecteurs est distincte : utiliser la
[fiche de comparaison de paire](gpg-comparaison-paire.md) seulement après
accord matériel et contrôle local de l'identité de la carte.

## Commandes

```bash
bash scripts/workstation/diagnose-gpg-smartcard.sh --readonly
```

Si les catégories indiquent une erreur, inspecter localement, après accord,
sans capture publique ni export du journal :

```bash
systemctl status pcscd.service --no-pager
journalctl --user -u gpg-agent.service -n 200 --no-pager
```

Ne publier aucune sortie brute de ces commandes. Ne pas redémarrer de service,
modifier de configuration, consulter de trousseau ou exporter de dump mémoire.

## Critères d'acceptation

Le diagnostic ne restitue aucun fragment libre de journal ni chemin GnuPG.
Au plus cinq catégories par journal : DEVICE_UNAVAILABLE, ACCESS_REFUSED,
TIMEOUT, ERROR_REPORTED. Les compteurs restent disponibles. Un journal vide,
inaccessible ou une lecture en échec ne prouvent ni panne ni absence d'erreur.
Une catégorie est un indice textuel, pas un diagnostic de cause racine.
Aucune conclusion sur l'état de la carte depuis ce préflight hôte.

## Reçu

NOT_RUN : services et lecteurs Workstation indisponibles sur devbox.
À compléter après exécution : SHA, date, responsable, statuts expurgés,
limites et éventuelle cause établie localement ; jamais d'identité de carte,
de chemin personnel ou de journal brut dans le reçu public.
