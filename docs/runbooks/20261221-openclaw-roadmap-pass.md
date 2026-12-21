# Passe roadmap du 21 décembre 2026 — confiance PKI

## Pourquoi

P1, `docs/roadmap-vault-pki.md` : éviter qu'une déclaration contradictoire
valide une politique de confiance PKI (infrastructure à clés publiques).
Base master `01688e4`, PR #26 fusionnée : les validateurs P1–P4 et les
premières fiches de réception sont historiques, pas créés par cette passe.

## Correction et preuve P1

Le lecteur JSON retenait silencieusement le dernier champ : cinq déclarations
avec doublons, dont audit désactivé puis activé, annonçaient un faux accord.
Les usages étendus de certificat (EKU) contenant un objet ou une liste
provoquaient quatre exceptions non gérées avant validation du type.

Commande : `AGENT_EXECUTION_MODE=offline python3 -m unittest discover -s tests -p test_pki_trust_policy.py -v`.
Avant : FAIL (5 échecs, 4 erreurs). Après : PASS, 8 tests. Les doublons identiques
sont aussi refusés ; codes et sorties expurgées conservés, aucun nouveau paquet.
La validation du type précède désormais la déduplication des EKU.

## Consolidation

- Statuts et preuves : ligne P1 actualisée, réception structurée et indexée ;
  ADR toujours PROPOSED, aucun état du labo déduit des tests.
- Doublons/obsolètes : base master et réalisations historiques réconciliées ;
  pas de second validateur ou copie de procédure de provisioning.
- Priorités : conserver les réceptions matérielles P0 et les secours avant
  toute écriture ; P1 en labo isolé avant prototype P2 matériel.
- Robustesse réalisée au même périmètre, pas de refactoring transversal
  artificiel. Performance NOT_RUN : aucune lenteur reproduite ; coder ne
  reprendra une optimisation qu'après mesure d'un problème sur cet item.

## Réception restante

| item | classe | blocage | fiche de recette ou question |
| --- | --- | --- | --- |
| P1 | RUNTIME | NOT_RUN : labo et preuves CA/CRL réelles absents sur devbox | Propriétaire et mainteneur PKI après revue ; [fiche](../recettes/pki-p1-confiance.md) (`docs/recettes/pki-p1-confiance.md`) |

L'approbation de l'ADR n'est pas simulée. Le défaut proposé reste l'absence
de déploiement de confiance ; toute mutation matérielle, signature ou
publication requiert un accord distinct, non donné par la passe.

## Item suivant — lot 0, déverrouillage Vaultwarden

P0 : `pass` chiffre le mot de passe via OpenPGP. Diagnostic et fiche existants
relus ; `AGENT_EXECUTION_MODE=offline python3 -m unittest discover -s tests -p test_pass_gpg_key_readonly.py -q` :
11 tests PASS. Pas de nouveau défaut reproduit, aucun appel réel GnuPG.
`ON_CARD_ONLY` reste une référence locale, pas la présence physique d'une
carte ni la preuve que les deux cartes déverrouillent le coffre. Fiche existante
conservée sans doublon ; seule la preuve du jour est ajoutée à la roadmap.

| item | classe | blocage | fiche de recette ou question |
| --- | --- | --- | --- |
| 0 — déverrouillage Vaultwarden par YubiKey | RUNTIME | NOT_RUN : matériel, magasin pass et coffre non accessibles sur devbox | Propriétaire après accord séparé de lecture et authentification ; [fiche](../recettes/lot-0-vaultwarden.md) (`docs/recettes/lot-0-vaultwarden.md`) |

## Item suivant — lot 0b, interchangeabilité

P0 : contrats et fiche relus ; `AGENT_EXECUTION_MODE=offline just yubikey-backup-five-test` :
10 tests PASS. Cinq volets restent `NO-GO` / `NOT_VERIFIED` ; défaut hôte
bloquant pour le matériel simulé. Aucun défaut supplémentaire reproduit,
aucune authentification réelle. Pas de seconde fiche ni changement artificiel.

| item | classe | blocage | fiche de recette ou question |
| --- | --- | --- | --- |
| 0b — paire de YubiKey interchangeables | RUNTIME | NOT_RUN : cartes, comptes et secours indépendants non accessibles ici | Propriétaire après accord d'authentification ; [fiche](../recettes/lot-0b-interchangeabilite.md) (`docs/recettes/lot-0b-interchangeabilite.md`) |

## Item suivant — lot 3, récupération age/SOPS

P0 : validateur et fiche relus ; `AGENT_EXECUTION_MODE=offline python3 -m unittest discover -s tests -p test_recovery_backup_attestation.py -q` :
10 tests PASS, dates calendaires canoniques, doublons contradictoires et
valeurs non booléennes refusés. Correctifs historiques conservés, aucun
défaut supplémentaire reproduit. Une attestation n'est pas une restauration ;
fiches existantes conservées et preuve du jour portée dans la roadmap.

| item | classe | blocage | fiche de recette ou question |
| --- | --- | --- | --- |
| 3 — récupération age/SOPS | RUNTIME | NOT_RUN : supports indépendants et secrets non disponibles sur devbox | Propriétaire après accord de restauration isolée ; [fiche](../recettes/lot-3-recuperation-age-sops.md) (`docs/recettes/lot-3-recuperation-age-sops.md`) |

## Item suivant — lot 4, escrow USB/NFS

P0 : sauvegardes de secours, contrats et fiche relus. Avec `AGENT_EXECUTION_MODE=offline`,
`python3 -m unittest discover -s tests -p test_usb_identity_backup_nfs4_acl.py -q` :
11 tests PASS ; `python3 -m unittest discover -s tests -p test_yubikey_escrow_nfs_copy.py -q` :
12 tests PASS. Permissions et publication sans écrasement simulées, aucun
SSH/NFS réel ni archive personnelle. Aucun nouveau défaut reproduit ; fiche
existante réutilisée, états historiques distingués de cette revérification.

| item | classe | blocage | fiche de recette ou question |
| --- | --- | --- | --- |
| 4 — escrow USB/NFS | RUNTIME | NOT_RUN : USB, montage NFS et droits effectifs indisponibles sur devbox | Propriétaire et mainteneur Compose après accords de lecture ; [fiche](../recettes/lot-4-escrow-usb-nfs.md) (`docs/recettes/lot-4-escrow-usb-nfs.md`) |
