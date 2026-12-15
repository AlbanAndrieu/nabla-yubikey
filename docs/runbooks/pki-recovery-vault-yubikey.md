# Runbook — reprise PKI Vault / YubiKey PIV (P4 roadmap-vault-pki)

Statut : **CODED, exercices NOT_RUN**. Ce document ne contient aucun secret, PIN/PUK, numéro de série ni clé privée. Toute action matérielle exige l'approbation explicite du propriétaire (voir `AGENTS.md`).

## Scénario : perte de la clé
- Détection : la YubiKey PIV 9A est introuvable ou inutilisable ; l'autre clé de la paire reste valide.
- Actions : 1) basculer sur la YubiKey secondaire (deux clés privées indépendantes) ; 2) demander la révocation du certificat de la clé perdue dans Vault (`pki/revoke`) ; 3) republier la CRL ; 4) vérifier le refus avec `just pki-cert-lifecycle <cert> <ca> <crl>` (attendu `PIV_CERT_LIFECYCLE:REVOKED`).
- Preuve attendue : état REVOKED, entrée d'audit Vault corrélée. Exercice : NOT_RUN.

## Scénario : remplacement
- Actions : 1) générer la clé **sur** la nouvelle YubiKey (`ykman`/PKCS#11, jamais d'export) ; 2) produire la CSR ; 3) signer par `pki/sign/<role>` ; 4) importer uniquement le certificat public ; 5) vérifier avec `just pki-csr-chain <csr> <cert> <ca>` (attendu `PIV_CSR_CHAIN_OK`).
- Ne pas écraser le certificat 9A existant ni la clé de gestion PIV sans approbation. Exercice : NOT_RUN.

## Scénario : backup de la CA
- Actions : sauvegarde chiffrée de la CA intermédiaire et des clés unseal Vault, **séparée** du NAS, copies de restauration testées en labo isolé ; Root CA hors ligne conservée à part.
- Preuve : attestation `just recovery-backup-attestation <fichier.json>` (attendu `RECOVERY_BACKUP_INDEPENDENT_ATTESTED`). Exercice de restauration : NOT_RUN.

## Scénario : indisponibilité Vault
- Impact : plus d'émission ni de révocation ; les certificats déjà émis restent valides jusqu'à expiration ; la CRL publiée reste servie tant que son cache n'expire pas.
- Actions : 1) unseal avec les parts conservées hors dépôt ; 2) sinon restaurer depuis le backup CA ; 3) contrôler `just pki-cert-lifecycle` sur un certificat de test (alerte J-60/J-30/J-7).
- Exercice : NOT_RUN.

## Scénario : restauration des données chiffrées
- Slot 9D : une clé non exportable perdue rend les données indéchiffrables : utiliser la récupération age/SOPS documentée dans [sops-age-usb-disaster-recovery.md](sops-age-usb-disaster-recovery.md) et la sous-clé OpenPGP ([openpgp-sous-cle.md](openpgp-sous-cle.md)).
- Exercice : NOT_RUN.

## Garde-fous
- Aucune clé privée dans Git, logs ou Vault PKI.
- Publication de la vue architecturale dans `nabla-site-alban` : hors périmètre de ce dépôt (autre dépôt, propriétaire).
