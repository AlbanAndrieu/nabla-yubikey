# Réception — PIV82, première identité age pour SOPS

## Item

Allocation conditionnelle du slot 82 de la [roadmap](../workstation-yubikey-gpg-vault-roadmap.md).
Le plan transactionnel existant est un document hors matériel, pas une
permission de provisionner. La réception multi-destinataires reste dans
[sa fiche distincte](age-destinataires-multiples.md).

## Préconditions

Responsable : propriétaire sur Workstation. Déclencheur : revue puis
accord de lecture d'une seule carte identifiée localement. Préserver PIV9A,
OTP2, clé de gestion et récupération logicielle indépendante.
La génération et chaque phase cryptographique exigent une décision
matérielle distincte [PIV82-ALLOCATION](../owner-questions.md).
Aucune création ni mutation autorisée par cette fiche.

## Commandes

Après accord de lecture, inventaire existant :

```bash
just piv-slots-readonly "$YUBIKEY_SERIAL_APPROVED"
```

Garder la sortie contenant la série en privé. `UNKNOWN` et `KEY_POSSIBLE`
bloquent ; `EMPTY_CONFIRMED` ne donne aucune autorisation d'écriture.
Revue hors matériel du plan existant (sortie privée également) :

```bash
python3 scripts/workstation/plan-age-yubikey-piv82-transaction.py   --serial "$YUBIKEY_SERIAL_APPROVED" --json
```

Le plan ne vérifie pas les preuves et refuse `--apply`. Ne pas lancer ses
phases matérielles depuis cette passe ni reprendre les commandes historiques
de provisionnement du runbook. Avant une décision future, revoir la version
du plugin et sa compatibilité AES dans le labo approuvé ; les assertions
historiques sur 0.5.1 ne sont pas une preuve actuelle de compatibilité.

## Critères d'acceptation

Disponibilité réelle reçue séparément de la décision de génération.
Ordre inventaire/authentification/génération/attestation/certificat/import/
interopérabilité préservé ; pas d'attestation d'un slot vide ni de faux
accord sur la seule base d'un certificat autosigné. Aucun changement SOPS
avant déchiffrement reçu sur les deux cartes et récupération indépendante.

## Reçu

- Statut : **NOT_RUN**, carte et état courant hors devbox ; génération en attente.
- Date UTC, SHA, accord de lecture et responsable : à renseigner.
- États expurgés du slot, limites et décision séparés ; aucun identifiant publié.
- Tests synthétiques du plan uniquement : aucune identité age créée.
