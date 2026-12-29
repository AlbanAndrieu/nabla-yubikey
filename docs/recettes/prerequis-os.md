# Réception — prérequis OS proposés à Ansible

## Item

P1 — Proposer à Ansible la liste minimale de prérequis OS sans les installer
 automatiquement. [Roadmap Workstation](../roadmap-workstation-yubikey.md).
La matrice existante couvre PC/SC, OpenSC, FIDO2 et ykman ; sa vérification
hors ligne ne prouve ni les versions ni l'installation des bibliothèques.

## Préconditions

Responsable : mainteneur ansible-workstation, avec le propriétaire du poste.
Déclencheur : revue de la Draft et accord explicite pour lire le PATH du poste.
Utiliser le SHA revu du dépôt ; aucune installation, modification de service,
lecture carte ou élévation de privilèges n'est autorisée par cette fiche.

## Commandes

Sur Workstation, après accord de lecture :

```bash
just os-prerequisites-proposal
```

La commande ne lance aucun binaire recensé et n'en lit aucune version.
Relire la matrice dans le dépôt OS autorisé : `gnupg + scdaemon` et
`libfido2-1 + fido2-tools` regroupent plusieurs paquets, la présence de `gpg`
ou `fido2-token` ne vérifie pas chacun d'eux. Le mainteneur choisit et épingle
séparément les versions compatibles avec sa distribution, sans les installer
au titre de cette recette. Aucun second collecteur matériel à créer.

## Critères d'acceptation

- Matrice JSON émise, propriétaire `ansible-workstation`, versions non épinglées.
- `FOUND_UNVERIFIED` signifie seulement exécutable trouvé dans le PATH ;
  `MISSING` n'est pas une preuve d'absence du paquet système.
- Statut `NO-GO` conservé, même si toutes les commandes sont trouvées.
- Revue des paquets et versions consignée dans le dépôt OS par son mainteneur ;
  adoption indépendante attestée, sans déduire une réception matérielle.
- Aucun chemin local, série, secret ou sortie brute sensible publié.

## Reçu

- Statut : **NOT_RUN**, poste et dépôt ansible-workstation hors périmètre devbox.
- Date UTC, SHA nabla-yubikey et SHA OS revus : à renseigner.
- Accord de lecture et responsable : à renseigner avant exécution.
- Commande, code de sortie et statuts expurgés : à renseigner ; le code 0
  signifie rapport émis, pas dépendances installées ou validées.
- Versions retenues et preuve d'adoption : à renseigner par le mainteneur OS.
