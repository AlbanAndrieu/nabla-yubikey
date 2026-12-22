# Réception P1 — confiance PKI

## Item

[Roadmap PKI P1](../roadmap-vault-pki.md) et
[ADR de confiance](../adr/adr-vault-pki-trust-20261214.md).
PKI désigne l'infrastructure de certificats ; CA une autorité de certification ;
CRL la liste des certificats révoqués. Le validateur contrôle une déclaration,
pas une autorité réelle. Aucun déploiement de confiance n'est implicite.

## Préconditions

Responsable : propriétaire et mainteneur PKI sur Workstation.
Déclencheur : revue de la Draft au SHA testé et accord explicite de lecture
des artefacts publics du labo isolé. Ne pas créer de CA, signer, importer ou
modifier une carte dans cette recette. Les étapes d'émission et de mutation
exigent une autorisation distincte ; utiliser des artefacts publics déjà préparés.
Ne jamais publier clés privées, jetons Vault, noms, séries ou sorties brutes.

## Commandes

Depuis le checkout au SHA testé, avec chemins locaux vers une déclaration
expurgée conforme à l'ADR et des certificats/CRL publics déjà disponibles :

```bash
just pki-trust-policy "$DECLARATION_PKI"
openssl verify -CAfile "$ROOT_CA_PUBLIC" "$INTERMEDIATE_CA_PUBLIC"
openssl crl -in "$CRL_PUBLIC" -noout -verify -CAfile "$INTERMEDIATE_CA_PUBLIC"
openssl verify -CAfile "$ROOT_CA_PUBLIC" -untrusted "$INTERMEDIATE_CA_PUBLIC" -CRLfile "$CRL_PUBLIC" -crl_check -purpose sslclient "$LEAF_PUBLIC"
```

Le dernier contrôle doit être exécuté sur un certificat valide puis sur un
certificat déjà révoqué du labo. Le refus attendu est l'erreur OpenSSL 23
(certificat révoqué) ; une autre erreur ne prouve pas la révocation.
`-purpose sslclient` vérifie l'usage clientAuth exigé par l'ADR.
Les chemins et sorties restent privés.
Vérifier séparément l'accessibilité des points CA/CRL depuis les validateurs
cibles selon les procédures approuvées du labo ; aucune adresse publique ou
nouvelle exposition réseau n'est créée par cette fiche.

## Critères d'acceptation

Déclaration acceptée sans doublons ni EKU mal typés ; chaîne racine/intermédiaire
valide, signature et fraîcheur de CRL contrôlées ; certificat valide accepté,
certificat révoqué refusé. Revue séparée des contraintes de noms, usages étendus
(EKU), rôles de signature, droits minimaux, audit et restauration des sauvegardes.
Un `PKI_TRUST_POLICY_OK` seul ne valide aucun de ces faits opérationnels.
Aucun ajout de CA au magasin de confiance de l'hôte ni à Entra ID.

## Reçu

NOT_RUN : labo Vault/CA/CRL non disponible sur la devbox.
À consigner après réception : SHA, date, responsable, résultat expurgé de chaque
critère, limites et décisions restantes. Ne jamais déclarer ACCEPTED sur la
seule base des tests hors ligne.
