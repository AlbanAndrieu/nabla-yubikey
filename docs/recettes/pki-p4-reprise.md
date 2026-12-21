# Réception P4 — reprise PKI

## Item

[Roadmap PKI P4](../roadmap-vault-pki.md) et
[runbook de reprise](../runbooks/pki-recovery-vault-yubikey.md).

## Préconditions

Responsable : propriétaire et mainteneur PKI sur Workstation ; mainteneur
nabla-site-alban pour la vue architecturale, dans une tâche séparée.
Déclencheur : revue de la Draft au SHA testé, laboratoire isolé préparé et
accords explicites par exercice. Sauvegardes indépendantes préalables.
Aucun secret, clé privée ou journal nominatif dans le dépôt ou le compte rendu.
Les commandes ci-dessous ne restaurent rien et ne modifient aucune carte.

## Commandes

Vérifier d'abord le contrat documentaire, puis les artefacts publics et
l'attestation expurgée produits par les exercices explicitement autorisés :

```bash
just pki-recovery-runbook
just pki-cert-lifecycle "$CERT_PUBLIC" "$CA_PUBLIC" "$CRL_PUBLIC"
just pki-csr-chain "$CSR_PUBLIC" "$CERT_PUBLIC" "$CA_PUBLIC"
just recovery-backup-attestation "$ATTESTATION_EXPURGEE"
```

Suivre les cinq scénarios du runbook sans recopier ici les opérations Vault,
la génération sur carte ni les accès aux sauvegardes. Une permission de lecture
n'autorise jamais restauration, unseal, révocation, import ou génération.

## Critères d'acceptation

Prouver séparément : perte (secours et refus du certificat révoqué), remplacement
(clé de test et chaîne), restauration CA depuis copie indépendante,
indisponibilité Vault (reprise isolée), restauration des données chiffrées.
Le contrat documentaire ou une attestation ne prouve pas une restauration.
La vue publique d'architecture exige une revue expurgée et une publication
explicitement autorisée dans nabla-site-alban ; elle n'est pas livrée ici.

## Reçu

NOT_RUN : Vault, supports de sauvegarde et cartes absents de la devbox ;
publication inter-dépôts hors périmètre de cette passe.
À compléter : SHA, date, responsables, résultat de chacun des cinq exercices,
limites et référence séparée de la vue. Aucun ACCEPTED sur tests seuls.
