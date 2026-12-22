# Réception P3 — expiration et révocation

## Item

[Roadmap PKI P3](../roadmap-vault-pki.md) : alertes d'expiration à 60, 30
et 7 jours, refus après révocation, sans inventaire nominatif public.

## Préconditions

Responsable : propriétaire et mainteneur PKI sur Workstation.
Déclencheur : revue de la Draft au SHA testé, accord de lecture des
certificats/CA/CRL publics du labo isolé. Utiliser des certificats de test
déjà émis/révoqués ; aucune émission, révocation, publication de CRL ou
rotation implicite. Les écritures Vault sont des opérations distinctes.

## Commandes

```bash
just pki-cert-lifecycle "$CERT_PUBLIC" "$CA_PUBLIC" "$CRL_PUBLIC"
```

Répéter avec les artefacts publics couvrant chaque horizon et un certificat
révoqué. Sans CA/CRL, la commande ne contrôle que l'expiration. Ne pas publier
les artefacts ni identités ; conserver seulement statut et code de sortie.

## Critères d'acceptation

OK et J-60 : code 0 ; J-30, J-7, EXPIRED et REVOKED : code 1.
CRL invalide et erreur de chaîne doivent être refusées, pas assimilées à
une révocation. Vérifier séparément la réception des alertes et leur
corrélation dans l'audit du labo, le renouvellement autorisé, la diffusion
et fraîcheur de CRL depuis les validateurs cibles. Aucune exposition WAN.

## Reçu

NOT_RUN : services PKI, audit, renouvellement et publication CRL absents
sur devbox. À compléter : SHA, date, responsable, résultat expurgé par
scénario, preuve des alertes et limites. Aucun ACCEPTED déduit des fixtures.
