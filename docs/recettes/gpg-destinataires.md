# Réception P0 — sous-clés et destinataires GPG

## Item

[Roadmap GPG](../workstation-yubikey-gpg-vault-roadmap.md) : identifier les
sous-clés de signature/chiffrement et les destinataires Git-crypt/PostgreSQL.

## Préconditions

Responsable : propriétaire sur Workstation et mainteneur des sauvegardes.
Déclencheur : revue au SHA testé et accord de lecture des métadonnées locales.
Ne lire ni exporter de clé privée, sauvegarde chiffrée ou magasin secret.
Les identifiants publics restent privés au poste, jamais dans le dépôt.
Le diagnostic pass existant ne couvre que sa configuration racine à un
seul destinataire, pas Git-crypt ni PostgreSQL ; ne pas extrapoler son verdict.

## Commandes

Après accord, consulter uniquement les métadonnées des clés publiques,
sans démarrer l'agent et sans transmettre la sortie brute :

```bash
gpg --batch --no-tty --no-autostart --with-colons --list-keys
```

Comparer localement capacités, validité et destinataires publics configurés
dans le dépôt Git-crypt et le job de sauvegarde PostgreSQL. Le mainteneur
sélectionne les sources exactes de configuration ; pas de recherche globale
dans les secrets ni de commande sur TrueNAS depuis cette recette.

## Critères d'acceptation

Chaque consommateur a une correspondance non ambiguë avec une sous-clé
valide pour son usage ; distinguer signature et chiffrement. Relever les
écarts sans changer aucun destinataire. Une référence publique ne prouve
ni disponibilité privée, ni présence physique, ni restauration réussie.
La sonde pass et ses 11 tests hermétiques ne prouvent que leur périmètre,
pas cet inventaire multi-consommateurs.

## Reçu

NOT_RUN : configurations réelles Git-crypt/PostgreSQL et métadonnées locales
indisponibles sur devbox. À compléter : SHA, date, responsable, couverture
par consommateur et écarts expurgés, sans identifiant ni sortie GnuPG brute.
