# Réception — sous-clés et destinataires GPG

## Item

P0 — Identifier les sous-clés de signature, de chiffrement et les
destinataires exacts Git-crypt / PostgreSQL.
[Roadmap](../workstation-yubikey-gpg-vault-roadmap.md).
Ne pas confondre le diagnostic du seul destinataire racine de `pass` avec
cet inventaire privé : sa couverture Git-crypt / PostgreSQL est absente.

## Préconditions

Responsable : propriétaire sur Workstation, mainteneur des sauvegardes pour
la configuration PostgreSQL.
Déclencheur : revue et accord explicite de lecture des seules métadonnées
publiques locales. Aucun secret, export de clé privée, PIN, mutation,
déchiffrement ou lecture de sauvegarde réelle dans cette réception.
Conserver les identifiants et leur correspondance hors du dépôt public.

## Commandes

```bash
# À exécuter localement seulement après accord de lecture ; ne pas partager
# cette sortie qui contient des identifiants publics mais personnels.
gpg --batch --no-tty --no-autostart --with-colons --list-keys
git config --get user.signingkey
```

Comparer localement capacités, validité et expiration des sous-clés avec
la configuration effective de chaque consommateur. Le chemin de la
configuration Git-crypt et du job de sauvegarde PostgreSQL doit être identifié
par son propriétaire avant lecture ; aucune commande générique ne doit
explorer HOME ou chercher des secrets. Si la configuration ne permet pas
d'établir le destinataire exact, noter UNKNOWN plutôt que l'inférer de `pass`.

## Critères d'acceptation

Une correspondance privée explicite par usage (signature, Git-crypt,
PostgreSQL), sans clé révoquée/expirée ni destinataire supposé. Preuve de
présence physique et restauration distinctes ; la liste publique locale
ne prouve ni clé privée disponible ni déchiffrement. Aucun identifiant dans
le reçu public, seulement couverture des usages et inconnues restantes.

## Reçu

- NOT_RUN : configuration réelle des consommateurs et métadonnées privées
  non accessibles dans la devbox.
- Date UTC, SHA exact et responsable : à renseigner après autorisation.
- Signature / Git-crypt / PostgreSQL : UNKNOWN tant que non examinés.
- Aucun export de clé, empreinte personnelle ou journal brut dans Git.
