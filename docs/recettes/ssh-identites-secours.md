# Réception — identités SSH FIDO2/PIV et secours

## Item

P2 — SSH FIDO2/PIV : identités distinctes par clé et récupération.
[Roadmap GPG](../workstation-yubikey-gpg-vault-roadmap.md) et
[runbook SSH](../runbooks/ssh-fido2.md). Défaut conservateur : conserver
les identités existantes et leur secours ; ne pas migrer vers PIV en
l'absence d'un consommateur qui l'exige. FIDO2 et PIV sont deux mécanismes
distincts ; une signature FIDO2 ne reçoit pas PIV.

## Préconditions

Responsable : propriétaire sur Workstation, mainteneur de chaque cible.
Déclencheur : revue de la Draft puis autorisation explicite de lecture
locale ; accord séparé pour authentification, PIN et toucher. Une seule
carte branchée, rôle confirmé localement avant tout essai. Arrêter au premier
refus de PIN, aucune boucle ni nouvelle inscription.

Préparer en privé une matrice cible → identité primaire → identité de
secours → mécanisme FIDO2/PIV. Comparer les clés publiques déjà disponibles
pour confirmer qu'elles sont distinctes ; deux noms de fichiers ne prouvent
pas deux clés. Aucun identifiant ni empreinte ne rejoint le dépôt public.
Si PIV n'est pas utilisé, noter « non applicable » avec la cible, pas « testé ».
Si PIV est requis mais non configuré, conserver NOT_RUN ; aucune génération
ni écriture dans un slot n'est autorisée par cette fiche.

## Commandes

Après accord de lecture locale et revue de la configuration SSH de confiance
(`Match exec` peut exécuter une commande même avec `ssh -G`) :

```bash
just ssh-fido2-readonly
```

Le diagnostic valide une configuration, pas une identité cryptographique ni
une connexion. Les noms `_sk` restent une convention, pas une preuve matérielle.
Pour GitHub uniquement, après accord d'authentification, choisir explicitement
un handle existant correspondant à la seule carte branchée ; conserver la
sortie en privé et ne jamais contourner la vérification de la clé de l'hôte :

```bash
SSH_AUTH_SOCK= ssh -F /dev/null -o IdentitiesOnly=yes -o ForwardAgent=no \
  -o ControlMaster=no -o ControlPath=none -o StrictHostKeyChecking=yes \
  -i "$SSH_IDENTITY_APPROVED" -T git@github.com
```

Rejouer séparément avec la carte de secours seule. GitHub renvoie normalement
un code 1 après authentification réussie sans shell : examiner le message
attendu, pas seulement le code. Aucun push requis. Recevoir ensuite la voie
de secours existante, sans les cartes et sans connexion multiplexée, avec
accord distinct ; ne jamais inscrire ni retirer une clé automatiquement.

Les cibles PIV ont des fournisseurs PKCS#11 et politiques propres : recevoir
leur configuration approuvée avec leur mainteneur, sans réutiliser cette
commande FIDO2 comme preuve PIV. Aucun nouveau fournisseur n'est installé ici.

## Critères d'acceptation

- Identités publiques distinctes vérifiées localement, pas simplement deux chemins.
- Authentification de chaque carte seule sur chaque cible approuvée, sans
  réutilisation d'une connexion maîtresse ni repli silencieux vers une autre clé.
- Secours indépendant reçu avec la primaire absente ; configuration actuelle
  préservée et aucune clé existante retirée.
- Transfert d'agent désactivé, vérification d'hôte conservée ; `IdentityFile none`
  n'est jamais compté comme une identité logicielle de secours.
- FIDO2, PIV, signature locale et connexion distante ont des résultats séparés.

## Reçu

- Statut : **NOT_RUN**, cartes et cibles privées indisponibles sur devbox.
- Date UTC, SHA, responsable et accords : à renseigner.
- Résultats expurgés par rôle/cible/mécanisme ; aucune clé, empreinte, PIN,
  série, chemin privé ni journal brut publié.
- Refus et preuves manquantes conservés, aucune réception déduite des tests.
