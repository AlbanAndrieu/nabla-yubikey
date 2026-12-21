# Passe roadmap du 21 décembre 2026 — confiance PKI

## Pourquoi

P1, `docs/roadmap-vault-pki.md` : éviter qu'une politique de confiance ambiguë
soit annoncée valide. Base master `01688e4` (PR #26), réalisations P0–P4
antérieures conservées comme historiques, aucune CA ni carte consultée.

## Correction et preuves

Le validateur JSON conservait la dernière occurrence d'un champ : trois
contradictions (audit, durée feuille et EKU) donnaient `PKI_TRUST_POLICY_OK`.
Deux EKU structurés provoquaient une exception avant le refus attendu.
Contrôle du type avant conversion en ensemble et rejet de tous les doublons
JSON ajoutés ; sortie expurgée et schéma fermé conservés, aucune dépendance.

`AGENT_EXECUTION_MODE=offline python3 -m unittest discover -s tests -p test_pki_trust_policy.py -v` :
avant FAIL (3 échecs, 2 erreurs), après PASS (8 tests). Ces tests synthétiques
ne prouvent ni CA réelle ni disponibilité de CRL. La recette de confiance
est préparée, pas exécutée. Porte complète : voir rapport au SHA publié.

## Consolidation

- Statuts/preuves : ligne P1 actualisée, ADR PROPOSED conservée, fiche indexée
  et liée aux roadmaps ; tests locaux séparés du laboratoire NOT_RUN.
- Doublons/obsolètes : aucun nouveau validateur ; correction de l'existant,
  déclarations historiques non présentées comme réalisations de cette passe.
- Priorités : réceptions de secours P0 avant adoption PKI ; aucune écriture
  carte ou installation de confiance ne découle de cette correction.
- Robustesse : refus déterministe des entrées ambiguës au même périmètre.
  Performance NOT_RUN, aucune lenteur mesurée ; coder reprendra uniquement
  sur reproduction d'un besoin, pas de refactoring artificiel.

## Réceptions restantes

| item | classe | blocage | fiche de recette ou question |
| --- | --- | --- | --- |
| P1 | RUNTIME | NOT_RUN : labo PKI et accord de confiance indisponibles sur la devbox | Propriétaire et mainteneur PKI après revue ; [fiche](../recettes/pki-p1-confiance.md) (`docs/recettes/pki-p1-confiance.md`) |

## Item suivant — lot 0

P0 : déverrouillage Vaultwarden via pass. Diagnostic, tests et fiche relus ;
`AGENT_EXECUTION_MODE=offline python3 -m unittest discover -s tests -p test_pass_gpg_key_readonly.py -q` :
11 tests PASS. Aucun nouveau défaut reproduit ; pas de code artificiel.
Statuts expurgés, absence d'autostart GnuPG et références ambiguës couverts.
La fiche existante reste applicable, sans copie supplémentaire.

| item | classe | blocage | fiche de recette ou question |
| --- | --- | --- | --- |
| 0 — déverrouillage Vaultwarden par YubiKey | RUNTIME | NOT_RUN : cartes, magasin pass et coffre indisponibles sur la devbox | Propriétaire après accord ; [fiche](../recettes/lot-0-vaultwarden.md) (`docs/recettes/lot-0-vaultwarden.md`) |

## Item suivant — lot 0b

P0 : chaque carte doit suffire seule. Contrat et fiche relus ;
`AGENT_EXECUTION_MODE=offline just yubikey-backup-five-test` : 10 tests PASS.
Les cinq volets restent NO-GO / NOT_VERIFIED, opt-in matériel simulé seulement.
Aucun nouveau défaut reproduit, pas de sonde dupliquée ni refactoring artificiel.

| item | classe | blocage | fiche de recette ou question |
| --- | --- | --- | --- |
| 0b — paire de YubiKey interchangeables | RUNTIME | NOT_RUN : comptes et authentifications matérielles indisponibles sur la devbox | Propriétaire après accord ; [fiche](../recettes/lot-0b-interchangeabilite.md) (`docs/recettes/lot-0b-interchangeabilite.md`) |

## Item suivant — lot 3

P0 : deux copies indépendantes et récupération isolée. Validateur et fiche
relus ; `AGENT_EXECUTION_MODE=offline python3 -m unittest discover -s tests -p test_recovery_backup_attestation.py -q` :
10 tests PASS, dont le rejet historique des dates ambiguës et doublons.
Aucun nouveau défaut reproduit ; déclaration humaine distincte de la preuve
physique. Pas de nouveau validateur ni de refactoring sans besoin mesuré.

| item | classe | blocage | fiche de recette ou question |
| --- | --- | --- | --- |
| 3 — récupération age/SOPS | RUNTIME | NOT_RUN : supports indépendants et restauration réelle indisponibles sur la devbox | Propriétaire après accord de restauration ; [fiche](../recettes/lot-3-recuperation-age-sops.md) (`docs/recettes/lot-3-recuperation-age-sops.md`) |

## Item suivant — lot 4

P0 : séquestre USB/NFS et permissions strictes. Contrats et fiche relus ;
`AGENT_EXECUTION_MODE=offline python3 -m unittest discover -s tests -p test_usb_identity_backup_nfs4_acl.py -q` :
11 tests PASS ; même commande avec `test_yubikey_escrow_nfs_copy.py` :
12 tests PASS. Refus d'écrasement et permissions simulées couverts ;
aucun accès SSH/NFS réel ni défaut nouveau reproduit, aucun code artificiel.

| item | classe | blocage | fiche de recette ou question |
| --- | --- | --- | --- |
| 4 — escrow USB/NFS | RUNTIME | NOT_RUN : USB, permissions NFS effectives et restauration indisponibles sur la devbox | Propriétaire et mainteneur Compose après accord ; [fiche](../recettes/lot-4-escrow-usb-nfs.md) (`docs/recettes/lot-4-escrow-usb-nfs.md`) |

## Blocage de publication observé

Le rapport final détecte la PR [#27](https://github.com/AlbanAndrieu/nabla-yubikey/pull/27),
ouverte non-Draft au SHA `7698d4d25cb99636d161c389eb0573c97a6924c6`.
Lecture du diff : elle corrige déjà les doublons JSON et EKU structurés P1 ;
son périmètre inclut aussi P2/P3/P4 et GPG. Ses trois contrôles au SHA exact
(Tests hermétiques, pre-commit, GitGuardian) sont SUCCESS. Ce n'est pas
la CI de notre lot. Aucune seconde PR créée, aucune modification de #27.

Le moteur n'avait annoncé aucune PR ouverte au démarrage, puis a bloqué
la publication concurrente. La consolidation en un commit corrige le
blocage des commits documentaires, pas celui de concurrence. Le correctif
P1 de cette passe est donc redondant avec #27, pas une livraison supplémentaire.
Responsable : mainteneur du dépôt pour la revue de #27 ; coder au prochain
triage après résolution de cette PR. Comparer alors les seules preuves
de réception encore utiles, sans rejouer un correctif déjà intégré.
Le lot 5 suivant est reporté à coder prochaine passe : borne du moteur atteinte,
trace `docs/roadmap.md` et fiche `docs/recettes/lot-5-protocole-materiel.md`.
