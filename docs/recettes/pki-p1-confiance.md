# Réception — P1 confiance PKI

## Item

P1 de la [roadmap Vault PKI](../roadmap-vault-pki.md) : vérifier la politique
de confiance décrite dans l'[ADR](../adr/adr-vault-pki-trust-20261214.md).
PKI désigne l'infrastructure de certificats ; une CA est une autorité de
certification, une CRL la liste des certificats révoqués. Les EKU limitent
les usages autorisés et les TTL les durées de validité.

## Préconditions

Responsable : propriétaire, avec le mainteneur du laboratoire Vault.
Déclencheur : revue de la Draft et accord explicite pour la réception en
laboratoire isolé. Aucun déploiement de confiance dans le système courant.
Disposer uniquement de certificats publics synthétiques de laboratoire,
d'une CRL et d'une déclaration expurgée au schéma `vault-pki-trust/v1`.
Les variables ci-dessous désignent ces fichiers locaux, jamais des secrets.
Aucune création de CA, émission, révocation, import carte ni modification
Vault n'est autorisée par cette fiche ; préparer ces opérations séparément
avec leur responsable et les accords nécessaires.

## Commandes

```bash
just pki-trust-policy "$POLITIQUE_LAB_JSON"
openssl verify -CAfile "$RACINE_LAB_PEM" "$INTERMEDIAIRE_LAB_PEM"
openssl verify -CAfile "$RACINE_LAB_PEM" -untrusted "$INTERMEDIAIRE_LAB_PEM" -purpose sslclient "$FEUILLE_LAB_PEM"
openssl crl -in "$CRL_LAB_PEM" -noout -verify -CAfile "$INTERMEDIAIRE_LAB_PEM"
openssl verify -CAfile "$CHAINE_CA_LAB_PEM" -CRLfile "$CRL_LAB_PEM" -crl_check -purpose sslclient "$FEUILLE_REVOQUEE_LAB_PEM"
```

La dernière commande doit échouer pour révocation ; une autre erreur ne
prouve pas le refus attendu. Garder les sorties OpenSSL privées. Les chemins
de CA sont explicites : ne rien ajouter au magasin de confiance système.
L'accessibilité CA/CRL depuis les validateurs, le cache, l'indisponibilité,
les rôles de signature, ACL, audit et restauration doivent être vérifiés
séparément dans le labo, pas déduits de la déclaration JSON.

## Critères d'acceptation

Déclaration acceptée, chaîne et signature CRL valides, certificat révoqué
refusé pour cette raison précise. Contrôler les contraintes de noms, EKU,
TTL et dates CRL contre l'ADR ; établir les preuves expurgées des endpoints,
du cache, des ACL, de l'audit et de la reprise. Un booléen déclaré vrai ne
prouve pas cette configuration réelle. Un contrôle absent garde P1 ouvert.
L'ADR reste PROPOSED tant que le propriétaire n'a pas approuvé sa mise en
application ; aucune confiance implicite dans une CA personnelle.

## Reçu

- Statut : NOT_RUN, laboratoire Vault et preuves CA/CRL absents sur devbox.
- Date UTC, SHA exact, responsable et accord : à renseigner.
- Déclaration, chaîne, CRL, révocation, endpoints/cache, ACL/audit/reprise :
  résultats expurgés à renseigner séparément, sans noms ni numéros de série.
- Aucun secret, clé privée, certificat nominatif ou sortie brute à publier.
