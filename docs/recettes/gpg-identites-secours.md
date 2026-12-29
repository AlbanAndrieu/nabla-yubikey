# Réception — deux identités GPG utilisables après panne

## Item

P0 — Concevoir deux identités matérielles utilisables après panne d'une clé.
[Roadmap GPG](../workstation-yubikey-gpg-vault-roadmap.md).
Choix conservateur : conserver les identités et inscriptions actuelles ;
préparer la matrice privée consommateur → identité → secours, sans générer
ni déplacer de clé et sans imposer de nouveau destinataire aux données.

## Préconditions

Responsable : propriétaire et mainteneur sauvegardes.
Déclencheur : revue de la Draft et réception de la [sauvegarde privée](gpg-sauvegarde-privee.md),
puis accords distincts pour lecture carte et opérations cryptographiques.
Une clé déjà sur carte n'est pas réputée exportable. Si aucun secours
indépendant n'existe, conserver NO-GO ; aucune migration implicite.

## Commandes

Après accord de lecture carte, diagnostics existants réalisés séparément,
une seule carte connectée ; sorties privées conservées localement. Comparer :

```bash
just yubikey-gpg-pair-compare "$PRIMARY_REPORT" "$BACKUP_REPORT"
```

Ce comparateur vérifie des verdicts de diagnostic, pas deux identités ni
leur aptitude au déchiffrement. Compléter la matrice privée selon la
[fiche destinataires](gpg-identites-destinataires.md), puis les opérations de
[signature et restauration](gpg-signature-restauration.md) avec chaque carte
seule, sans détruire ni désactiver la première carte pour simuler une panne.

## Critères d'acceptation

Chaque consommateur a une voie de secours reçue sans la carte primaire.
Pour une même sous-clé sur deux cartes : escrow restaurable reçu avant
transfert, opération matérielle soumise à décision séparée. Pour des identités
distinctes : chaque consommateur doit accepter le second destinataire ;
aucune garantie de compatibilité de pass ou Git-crypt inférée ici.
Choix alternatif documenté en privé, pas de réécriture automatique des données.
Le diagnostic seul ne prouve pas le secours ni l'indépendance des supports.

## Reçu

- Statut : **NOT_RUN**, cartes et matrice privée indisponibles sur devbox.
- Date UTC, SHA, accords et responsable : à renseigner.
- Chaque consommateur et secours : résultat expurgé distinct, sans identifiant.
- Limites et décisions de mutation encore ouvertes : à renseigner.
- Aucune génération, suppression, inscription ou migration autorisée ici.
