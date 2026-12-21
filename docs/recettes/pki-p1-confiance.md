# Réception — P1 confiance PKI

## Item

P1 de la [roadmap Vault PKI](../roadmap-vault-pki.md) : politique de confiance
PKI (infrastructure à clés publiques), racine hors ligne et intermédiaire
Vault. L'[ADR](../adr/adr-vault-pki-trust-20261214.md) reste PROPOSED.

## Préconditions

Responsable : propriétaire et mainteneur PKI sur Workstation / labo isolé.
Déclencheur : revue de la Draft et accord de lecture des seuls documents
publics du labo. Aucune génération, signature, import, révocation, mutation
PIV, déploiement de confiance ou connexion Vault autorisée par cette fiche.
Préparer localement une déclaration expurgée conforme à l'ADR et les seuls
certificats/CRL publics d'un labo existant ; aucune clé privée ni identité réelle
à copier dans Git. Ne pas déclarer vrais les contrôles non effectués.

## Commandes

```bash
just pki-trust-policy "$PKI_DECLARATION_JSON"
# Lecture locale uniquement, sur documents publics du labo approuvé.
openssl verify -CAfile "$PKI_ROOT_PEM" "$PKI_INTERMEDIATE_PEM"
openssl verify -CAfile "$PKI_ROOT_PEM" -untrusted "$PKI_INTERMEDIATE_PEM" \
  -CRLfile "$PKI_CRL_PEM" -crl_check -purpose sslclient "$PKI_LEAF_PEM"
openssl crl -in "$PKI_CRL_PEM" -noout -lastupdate -nextupdate
```

Répéter la vérification du certificat avec un certificat de labo déjà révoqué
et sa CRL correspondante : il doit être refusé. Ces commandes ne testent pas
la disponibilité réseau des endpoints ; le mainteneur PKI relève séparément
accessibilité, cache et comportement en cas d'indisponibilité sur les
validateurs autorisés. Sans labo ou preuves existantes, conserver NOT_RUN ;
ne pas en créer ni modifier implicitement pour cette recette.

## Critères d'acceptation

Déclaration sans doublon ni valeur structurée EKU ; statut
`PKI_TRUST_POLICY_OK`, code 0. Ce résultat ne prouve que sa cohérence.
Chaîne valide, usages étendus (EKU) et contraintes de noms conformes à l'ADR,
TTL ordonnés, CRL à jour et certificat révoqué refusé. Vérifier séparément
sauvegarde restaurable, ACL et audit : booléens déclarés ≠ preuves réelles.
Tout volet absent reste NOT_RUN, aucune acceptation globale par déduction.

## Reçu

- Statut : NOT_RUN, labo et preuves PKI absents de la devbox.
- Date UTC, SHA exact, responsable et accord de lecture : à renseigner.
- Déclaration, chaîne, révocation, endpoints, reprise, ACL/audit : états séparés.
- Aucun nom de certificat, numéro de série, chemin privé ou sortie brute publique.
