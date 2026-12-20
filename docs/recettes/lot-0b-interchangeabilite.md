# Réception — 0b — paire de YubiKey interchangeables

## Item

P0 — 0b — paire de YubiKey interchangeables. [Roadmap active](../roadmap.md) et
[trace de la passe](../runbooks/20261220-openclaw-roadmap-pass.md).
Statut de réception : **NOT_RUN** ; fiche préparée hors ligne, pas de preuve matérielle.

## Préconditions

Accord explicite pour les authentifications, accès privé aux comptes concernés et secours indépendant conservé. Identifier localement chaque carte, une seule connectée ; ne retirer aucune inscription existante.

Responsable : Propriétaire sur Workstation.
Déclencheur : revue de la PR Draft puis accord explicite pour la réception
concernée. Cette fiche n'accorde aucune mutation ni accès supplémentaire.

## Commandes

Précontrôle hôte existant, après accord de lecture (ne prouve aucune authentification) :

```bash
just ssh-fido2-readonly
```

Réception interactive, pas de commande automatique d'inscription :
1. Consulter la liste des clés de chaque site (une liste résidente ne suffit pas).
2. Tester chaque carte seule avec le site déjà configuré selon la partie
   « Tests » du [runbook WebAuthn](../runbooks/vaultwarden-webauthn.md).
3. Tester SSH selon le [runbook SSH FIDO2](../runbooks/ssh-fido2.md),
   uniquement après accord d'authentification et sans modifier les clés SSH.

Une clé manquante bloque ce volet : son inscription exige une autre décision.
Aucun retrait OTP/NAS, changement OATH ni réécriture du slot 2.

## Critères d'acceptation

Les deux clés sont présentes dans la liste de chaque site prévu et chacune fonctionne seule. Le secours indépendant est disponible. Publier seulement les statuts par volet, sans identifiant de compte ; distinguer les sites non testés.

## Reçu

- Statut : NOT_RUN (devbox sans accès matériel/hôte autorisé ; dépendances
  externes non disponibles dans cette passe).
- Date UTC, SHA exact du dépôt et éventuel SHA externe : non renseignés.
- Accord et responsable d'exécution : à renseigner avant la réception.
- Commandes réellement exécutées, codes de sortie et statuts expurgés : à renseigner.
- Portée, limites et volets non exécutés : à renseigner, jamais de PASS implicite.
- Aucun secret, série, empreinte personnelle, chemin privé ou sortie brute dans Git.
