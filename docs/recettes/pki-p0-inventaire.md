# Réception — P0 inventaire PIV

## Item

P0 de la [roadmap Vault PKI](../roadmap-vault-pki.md) : distinguer certificat
présent, clé possible et état inconnu sans exposer une identité de carte.

## Préconditions

Responsable : propriétaire sur Workstation.
Déclencheur : revue de la Draft et accord explicite de lecture PIV.
Carte identifiée localement, une seule connectée. Numéro de série uniquement
local ; jamais dans un reçu public. Aucun PIN, export de certificat, import
ou génération n'est autorisé par cette fiche.

## Commandes

```bash
just piv-slots-readonly "$YUBIKEY_SERIAL_LOCAL"
```

Répéter séparément avec chaque carte approuvée. La sortie contient la série :
la conserver privée et ne publier que les états expurgés par rôle de carte.
Se référer également à la [fiche lot 5](lot-5-protocole-materiel.md).

## Critères d'acceptation

Les 24 slots (9A/9C/9D/9E et 82–95) ont un état explicite. `CERT_PRESENT`,
`KEY_POSSIBLE`, `EMPTY_CONFIRMED` et `UNKNOWN` ne sont pas interchangeables.
Un état inconnu bloque la réception complète ; `status=NO-GO` reste la
limite de sûreté, même si le code de sortie de l'inventaire vaut 0.
La sonde ne couvre pas SAN/EKU, CRL/CDP ni l'attestation complète : ces volets
restent NOT_RUN, à examiner par le propriétaire dans une revue PKI privée
séparée, sans élargir ici la sortie publique aux identifiants de certificats.

## Reçu

- Statut : NOT_RUN, cartes absentes et lecture non autorisée sur la devbox.
- Date UTC, SHA exact, accord et responsable : à renseigner.
- États par rôle et slot, code de sortie et limites : à renseigner expurgés.
- SAN/EKU, CRL/CDP et attestation : non vérifiés ; aucune sortie brute publique.
