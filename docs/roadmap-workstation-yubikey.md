# Roadmap nabla-compose — YubiKey et intégrations workstation

> **Réconciliation du 20/12/2026 :** document historique Compose, pas une seconde
> file d'extraction. Le cutover [Compose #317](https://github.com/AlbanAndrieu/nabla-compose/pull/317)
> est fusionné depuis le 01/11 et [YubiKey #1](https://github.com/AlbanAndrieu/nabla-yubikey/pull/1)
> depuis le 02/11 (états GitHub revérifiés). Les diagnostics client appartiennent
> à `nabla-yubikey` ; infrastructure à Compose, OS à `ansible-workstation`.
> La [roadmap active](roadmap.md) fait foi ; les attestations ci-dessous restent
> datées et ne prouvent aucune réception matérielle courante.

**Date : 27 octobre 2026**. Ceci est le volet de la roadmap **propre à Compose**, sans recopier les actions système ou shell d'autres dépôts. Décision : [ADR Option A](adr/adr-workstation-option-a.md). Références déjà existantes : [inventaire des capacités](workstation-yubikey-full-capabilities.md), [runbook secondaire cinq chantiers](runbooks/yubikey-backup-five-execution.md) et [roadmap PIV/GPG](workstation-yubikey-gpg-vault-roadmap.md).

| Priorité | Action | Validation / gate | État |
| --- | --- | --- | --- |
| P0 | Maintenir **un seul owner** pour les diagnostics OTP2, FIDO2, SSH-sk, PIV, GPG/OpenPGP, age, escrow | Tous les scripts matériels restent sous `scripts/workstation/` ; aucun write automatique | **CODED / TESTED le 20/12** : centralisation locale vérifiée par les 4 tests hermétiques de `tests/test_single_diagnostic_owner.py` ; aucun défaut reproduit. Intégration Ansible externe **NOT_RUN**, à vérifier par son mainteneur ; ne pas déduire un retrait restant du seul état historique ; [fiche de réception](recettes/responsable-diagnostics.md), NOT_RUN |
| P0 | Distinguer l'escrow age **validé** du provisioning PIV82 et du PRA restant | Deux archives chiffrées sur supports distincts, chacune restaurée et identité historique confirmée ; phrase secrète accessible hors SanDisk/workstation/NAS **non attestée** | **Sauvegarde/restauration DONE ; PIV82/PRA NO-GO**, aucune mutation matériel |
| P0 | Contrat inter-dépôts pour PAM / dépendances YubiKey | Compose ne touche pas `/etc/pam.d` ; Ansible audite PAM sans muter | Part code **CODED/TESTED hors ligne**, revérifiée le 20/12 (4 tests PASS) : `tests/test_pam_contract.py` (aucune mutation PAM dans scripts/recettes, sondes `pam_fallback` = `NOT_VERIFIED`) ; audit PAM côté `ansible-workstation` et acceptation du propriétaire non vérifiés (`NOT_RUN`) ; [fiche de réception](recettes/contrat-pam.md), NOT_RUN |
| P1 | Harmoniser les commandes de préflight YubiKey dans les runbooks actifs | Un seul chemin `--readonly` sans SCD, PIN, PUK ni mutation de slots | Part code **CODED/TESTED hors ligne**, revérifiée le 20/12 (2 tests PASS, trois modes simulés) : `diagnose-gpg-smartcard.sh` prend `--readonly` par défaut (sans SCD ni `gpg --card-status`), test `test_gpg_smartcard_readonly_preflight_never_touches_card` ; recette sur la workstation `NOT_RUN` (propriétaire) ; [fiche de réception](recettes/preflight-gpg.md), NOT_RUN |
| P1 | Proposer à Ansible la liste minimale de prérequis OS sans les installer automatiquement | Matrice versions/dépendances (pcscd, libfido2, opensc, ykman) expurgée | Part code **CODED/TESTED hors ligne**, revérifiée le 20/12 (7 tests PASS) : `just os-prerequisites-proposal` (`scripts/workstation/propose-os-prerequisites.py`, présence PATH seulement, sans version ni installation), `tests/test_os_prerequisites_proposal.py` ; **29/12 : 7 tests hermétiques PASS**, code existant conservé ; adoption par `ansible-workstation` et épinglage des versions `NOT_RUN` (mainteneur OS), [fiche de réception](recettes/prerequis-os.md) |
| P1 | Définir sauvegarde indépendante des artefacts de récupération sensibles | Restic chiffré ou coffre chiffré validé, copie hors NAS, restauration prouvée | Part code **CODED/TESTED hors ligne** : `just recovery-backup-attestation <fichier.json>` (`scripts/workstation/verify-recovery-backup-attestation.py`, `tests/test_recovery_backup_attestation.py`) évalue six booléens + date expurgés (phrase secrète hors SanDisk/NAS, copie chiffrée hors NAS, restauration depuis cette copie), refuse toute autre clé, échoue fermé. Copie hors NAS, restauration et phrase secrète indépendante `NOT_RUN` (propriétaire, voir runbook `20261205`) ; aucun secret sur Git ; **20/12 : dates hors schéma refusées ; **29/12 : lecture bornée après contrôle de taille, 11 tests PASS**** (trois faux accords reproduits puis corrigés) ; [fiche](recettes/sauvegarde-independante.md), réception NOT_RUN |
| P2 | Débloquer éventuellement PIV82 après les gates et décision humaine explicite | Génération supervisée 0x82 seulement ; OTP2/PIV9A inchangés | **NO-GO** jusqu'aux preuves ; rapport de préparation corrigé (échoue fermé sans preuves, 3 tests CLI), décision et recette matérielle restent au propriétaire ; **20/12 : 7 tests de préparation PASS**, décision **matériel** distincte, aucun défaut supplémentaire reproduit |
| P2 | Intégrer les preuves autorisées au catalogue sécurité | Métadonnées de conformité seulement, aucune identité unique de carte | Part code **CODED/TESTED hors ligne** : `just compliance-catalog-entry <fichier.json>` (`scripts/workstation/build-compliance-catalog-entry.py`, `tests/test_compliance_catalog_entry.py`) n'accepte qu'un schéma fermé (5 booléens, facteur de forme énuméré, version majeure du firmware, date), refuse toute autre clé (numéro de série, empreinte, chemin) et échoue fermé. Déclaration réelle du propriétaire et ingestion dans le catalogue sécurité `NOT_RUN` (propriétaire, voir runbook `20261205`) ; **20/12 : schéma renforcé**, doublons, types structurés et dates ambiguës refusés (9 tests PASS, rouge puis vert) ; [fiche](recettes/catalogue-conformite.md), NOT_RUN |

**Propriétaires des autres étapes :** `dotfiles` pour shell/terminal et `ansible-workstation` pour OS, système PAM, paquets, réseau, snapshots et sauvegarde Restic. Les runbooks hardware de Compose ne deviennent pas des rôles Ansible.

**P1 NFS actuel (preuves 30/10, sans mutation) :** l'export de
sauvegarde est actif et accessible en écriture, sans filtres `hosts`
ou `networks` au niveau partage, avec `security=DEFAULT_UNVERIFIED`.
Les trois flags sont documentés dans la
[roadmap transversale](https://github.com/AlbanAndrieu/nabla-compose/blob/master/docs/roadmap-openclaw-yubikey-extraction-20261030.md).
La sonde clients TCP/2049 a initialement retourné
`SS_RESPONSE_UNVERIFIED` ; la correction du parseur `ss` a été **revalidée**
sur TrueNAS depuis un worktree PR #300 au SHA `245bd928` : **8/8 tests PASS**,
`TCP_SNAPSHOT_OBSERVED`, **1 session TCP et 1 pair distinct** sur tous les
exports NFS. Ce n'est ni un inventaire spécifique de l'export `lab` ni une
liste exhaustive : `all_clients_enumerated=false` et
`consumer_allowlist_verified=false`. La suite reste read-only ; une
allowlist ne doit pas être construite depuis les seules connexions
du moment. [Matrice d'extraction](migrations/workstation-yubikey-extraction-20261030.md).

**Sans consentement :** aucune rotation de PIN/PUK, clé PIV AES256, changement OTP2, reset PIV, export de clés GPG ou activation PAM. Pas d'automerge ni de CI payante, tests offline avant manipulation supervisée.
