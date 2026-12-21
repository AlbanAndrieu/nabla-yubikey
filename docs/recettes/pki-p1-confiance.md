# Réception — P1 confiance PKI

## Item

P1 de la [roadmap Vault PKI](../roadmap-vault-pki.md) : politique de confiance
de l'infrastructure à clés publiques (PKI), avec autorité racine hors ligne
et autorité intermédiaire Vault. [ADR](../adr/adr-vault-pki-trust-20261214.md)
toujours PROPOSED ; aucune installation de confiance implicite.

## Préconditions

Responsable : propriétaire et mainteneur PKI sur Workstation.
Déclencheur : revue de la Draft et accord explicite pour le labo isolé.
Utiliser uniquement des certificats publics et une déclaration expurgée au
schéma `vault-pki-trust/v1`. Aucun secret, jeton Vault ou identifiant personnel
public. Les créations de CA, modifications Vault et opérations sur carte
requièrent des accords séparés ; elles ne sont pas exécutées par cette fiche.

## Commandes

```bash
just pki-trust-policy "$DECLARATION_PKI_LOCALE"
# Fichiers publics du labo, obtenus par le mainteneur après accord distinct :
openssl verify -CAfile "$ROOT_CA_LAB" "$INTERMEDIATE_CA_LAB"
openssl crl -in "$CRL_LAB" -noout -verify -CAfile "$INTERMEDIATE_CA_LAB"
openssl verify -CAfile "$ROOT_CA_LAB" -untrusted "$INTERMEDIATE_CA_LAB" \
  -CRLfile "$CRL_LAB" -crl_check "$CERTIFICAT_LAB_VALIDE"
openssl verify -CAfile "$ROOT_CA_LAB" -untrusted "$INTERMEDIATE_CA_LAB" \
  -CRLfile "$CRL_LAB" -crl_check "$CERTIFICAT_LAB_REVOQUE"
```

Les sorties OpenSSL peuvent identifier les certificats : les garder privées.
La dernière commande doit échouer pour révocation, pas pour un fichier absent.
La publication et l'accessibilité réelle de la liste de révocation (CRL),
son cache et son indisponibilité se vérifient dans le labo privé ; ces commandes
locales ne démontrent pas la disponibilité de ses endpoints.

## Critères d'acceptation

Déclaration refusée en cas de doublon, mauvais type ou exigence non satisfaite.
Chaîne de confiance valide, signature CRL vérifiée, certificat valide accepté
et certificat révoqué refusé ; CRL non périmée et accessible aux validateurs.
Contraintes de noms, usages autorisés (EKU), durées de validité (TTL), rôles,
moindre privilège, audit et sauvegarde/reprise revus selon l'ADR.
`PKI_TRUST_POLICY_OK` ne prouve que la cohérence déclarative, jamais le labo.
Aucune CA personnelle ajoutée au système ou à Entra ID ; ADR non approuvée
implicitement par un résultat de test.

## Reçu

- Statut : NOT_RUN, labo PKI indisponible sur la devbox.
- Date UTC, SHA exact, responsable et accord : à renseigner.
- Codes de sortie et raisons expurgées des scénarios valide/révoqué : à renseigner.
- Accessibilité, cache, audit et restauration : preuves séparées à renseigner.
- Approbation ADR : distincte du test hors ligne, toujours en attente de revue.
