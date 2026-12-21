# Réception — P4 reprise PKI

## Item

P4 de la [roadmap Vault PKI](../roadmap-vault-pki.md) : recevoir séparément
les cinq exercices du [runbook](../runbooks/pki-recovery-vault-yubikey.md).

## Préconditions

Responsable : propriétaire et mainteneur du laboratoire Vault ; mainteneur
`nabla-site-alban` pour la vue publique.
Déclencheur : revue de la Draft, réception P1/P2/P3 et accords par exercice.
Utiliser seulement un laboratoire isolé, cartes de test, sauvegardes
indépendantes déjà approuvées. Aucun secret ni donnée persistante de
production à modifier. Cette fiche n'autorise ni restauration, unseal,
génération, révocation, import carte ni publication publique.

## Commandes

```bash
just pki-recovery-runbook
just pki-cert-lifecycle "$CERTIFICAT_LAB_PEM" "$CA_LAB_PEM" "$CRL_LAB_PEM"
just pki-csr-chain "$CSR_LAB_PEM" "$CERTIFICAT_LAB_PEM" "$CA_LAB_PEM"
just recovery-backup-attestation "$ATTESTATION_EXPURGEE_JSON"
```

Ces commandes contrôlent des documents et fichiers locaux ; elles n'exécutent
pas les exercices. Appliquer séparément les procédures du runbook uniquement
après accords spécifiques. L'attestation JSON est déclarative, pas une preuve
de restauration. Aucun script de publication du site n'est lancé ici.

## Critères d'acceptation

Preuves expurgées distinctes pour perte, remplacement, backup CA,
indisponibilité Vault et restauration chiffrée. Les cinq exercices restent
NOT_RUN tant que leurs preuves réelles ne sont pas reçues, même si le
validateur documentaire répond OK. Vérifier secours et refus après révocation,
restauration indépendante, intégrité des données et reprise du service.
La vue publique exige une modification revue dans `nabla-site-alban` et
l'accord de publication ; aucune affirmation de déploiement depuis ce dépôt.

## Reçu

- Statut : NOT_RUN, supports, secrets et laboratoire indisponibles ici.
- Date UTC, SHA exact, responsable et accords : à renseigner.
- Cinq exercices : statuts expurgés séparés, sans backup ni secret.
- Vue publique : NOT_RUN, trace à établir par le mainteneur du site après
  réception de l'architecture et accord de publication.
