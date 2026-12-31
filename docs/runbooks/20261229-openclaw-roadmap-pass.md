# Passe roadmap du 29 décembre 2026

## Objectif et preuves
Priorité `CI_ROUGE` : rétablir les contrôles natifs inchangés. CI master
[51802112547](https://github.com/AlbanAndrieu/nabla-yubikey/actions/runs/51802112547) :
Tests hermétiques PASS, pre-commit FAIL à son étape de vérification.
`gh run view --log-failed` ne fournit pas de contenu ; le téléchargement des
logs échoue sur le stockage externe (proxy 403). Les métadonnées et
l'annotation GitHub attestent l'étape en échec, pas son détail.

Reproduction locale : `pre-commit run --all-files --show-diff-on-failure`
FAIL (`end-of-file-fixer`, cinq fichiers OpenSpec sans saut final).
Après correction native des cinq fins de fichiers, même commande PASS.
Aucun contrôle modifié ; la preuve locale ne constitue pas une CI distante.

## Consolidation

Prérequis Ansible : conserver la matrice existante (option réversible) ;
son adoption externe appartient au mainteneur Ansible, hors périmètre.

- Statuts : PT-01 historique conservé ; PT-01/R2 spécifié mais non reçu.
- Doublons et obsolètes : la synthèse datée du 21/12 est remplacée ; les
  réceptions historiques ne sont pas attribuées à cette passe.
- Recommandation : avancer la tâche 1.1 hermétique PT-01/R2 après réparation
  de la CI ; contrat commun et réception réelle restent séparés.

## Réceptions et décisions reprises sans changement

Ces dépendances du runbook du 20/12 restent non reçues ; elles sont reprises
ici car le moteur lit la dernière trace. Aucun nouveau résultat matériel.
Le test `test_roadmap_recettes` a détecté leur omission initiale ; tableau
restauré, test inchangé. Logs distants inaccessibles, diagnostic local possible.

| item | classe | blocage | fiche de recette ou question |
| --- | --- | --- | --- |
| 5 — protocole matériel | RUNTIME | NOT_RUN : aucune YubiKey ou lecture matérielle autorisée sur la devbox | Propriétaire sur Workstation, après accord de lecture : `just applets-readonly` successivement avec chaque clé seule. Vérifier `status` dans le JSON, le code 0 signifie seulement rapport émis. Pour PIV, `just piv-slots-readonly <série-locale>` après accord explicite ; ne pas publier série ou sortie brute. Suivre le runbook d'inventaire et la procédure PIV82 existante pour confirmer séparément l'état de 0x82, sans écrire sur la carte ; [fiche de réception](../recettes/lot-5-protocole-materiel.md) (`docs/recettes/lot-5-protocole-materiel.md`) |
| 0 — déverrouillage Vaultwarden par YubiKey | RUNTIME | NOT_RUN : pas de carte, coffre ou accès GnuPG réel autorisé ici ; une référence locale ne prouve pas la présence physique ni la restauration | Propriétaire après accord de lecture sur Workstation : `just yubikey-pass-key-readonly`, puis preuves de sauvegarde restaurable et de fonctionnement des deux cartes seules selon `openpgp-sous-cle.md` ; aucune écriture implicite ; [fiche de réception](../recettes/lot-0-vaultwarden.md) (`docs/recettes/lot-0-vaultwarden.md`) |
| 0b — paire de YubiKey interchangeables | RUNTIME | NOT_RUN : inscriptions FIDO2, authentifications, coffres et cartes hors périmètre de la devbox | Propriétaire : contrôler la liste des deux clés par site puis chacune seule selon `vaultwarden-webauthn.md` et `ssh-fido2.md` ; conserver les secours avant toute suppression ; [fiche de réception](../recettes/lot-0b-interchangeabilite.md) (`docs/recettes/lot-0b-interchangeabilite.md`) |
| 0b — paire de YubiKey interchangeables | DÉCISION (matériel) | Suppression de copie NAS, OTP et OATH exigent des accords distincts | Propriétaire : arbitrer les points 3, 8 et 10 de « Paire de YubiKey » après preuve de secours indépendant ; aucune mutation implicite |
| 3 — récupération age/SOPS | RUNTIME | NOT_RUN : supports USB/hors NAS et secrets indisponibles ici, restauration réelle non exécutée | Propriétaire : restauration isolée depuis chaque support indépendant, puis `just recovery-backup-attestation <fichier.json>` avec booléens/date expurgés selon `pki-recovery-vault-yubikey.md` ; ne publier aucun secret ; [fiche de réception](../recettes/lot-3-recuperation-age-sops.md) (`docs/recettes/lot-3-recuperation-age-sops.md`) |
| 4 — escrow USB/NFS | RUNTIME | NOT_RUN : USB, montage NFS réel, permissions effectives et restauration indisponibles sur la devbox | Propriétaire après accord de lecture sur Workstation : `just yubikey-escrow-usb-status`, puis `just yubikey-escrow-usb-identity-check` si support accessible ; contrôle serveur avec le mainteneur Compose, restauration isolée séparée, aucune écriture implicite ; [fiche de réception](../recettes/lot-4-escrow-usb-nfs.md) (`docs/recettes/lot-4-escrow-usb-nfs.md`) |
| 8 — intégration dans Compose | DÉCISION (fusion) | Choix de la révision figée et du consommateur Compose non approuvé ; aucun submodule automatique autorisé | Propriétaire après revue de cette Draft : choisir le SHA testé et le consommateur ; mainteneur Compose pour la modification dans son dépôt |
| 8 — intégration dans Compose | RUNTIME | NOT_RUN : checkout Compose de référence absent sur cette devbox ; le cutover historique a supprimé les anciennes copies, aucune parité réelle déduite des fixtures | Mainteneur Compose : fournir une référence locale revue contenant le contrat à comparer, puis `COMPOSE_ROOT=<checkout-revu> just compose-contract` ; `just parity-tests` seulement si la source historique attendue existe ; choisir le contrat du consommateur actuel séparément ; [fiche de réception](../recettes/lot-8-contrat-compose.md) (`docs/recettes/lot-8-contrat-compose.md`) |
| Maintenir un seul owner pour les diagnostics OTP2, | RUNTIME | NOT_RUN : intégration Ansible hors des dépôts autorisés, aucune inspection de son exécution | Mainteneur ansible-workstation : vérifier l'absence de diagnostics matériels dupliqués et l'adoption du dépôt dédié ; déclencheur : revue de la migration historique, sans mutation ni transfert de secret ; [fiche de réception](../recettes/responsable-diagnostics.md) (`docs/recettes/responsable-diagnostics.md`) |
| Contrat inter-dépôts pour PAM / dépendances YubiKe | RUNTIME | NOT_RUN : audit PAM Workstation et dépôt Ansible hors périmètre, aucune configuration système réelle consultée | Mainteneur ansible-workstation et propriétaire : audit PAM en lecture seule après accord explicite et preuve du secours d'authentification ; aucune activation PAM autorisée par ces tests ; [fiche de réception](../recettes/contrat-pam.md) (`docs/recettes/contrat-pam.md`) |
| Harmoniser les commandes de préflight YubiKey dans | RUNTIME | NOT_RUN : configuration GPG/PCSC de la Workstation non accessible ici ; tests de commandes simulées uniquement | Propriétaire après accord de lecture hôte : `bash scripts/workstation/diagnose-gpg-smartcard.sh --readonly` ; ne pas publier la sortie brute, aucun `--check` ni accès carte implicite ; [fiche de réception](../recettes/preflight-gpg.md) (`docs/recettes/preflight-gpg.md`) |
| Définir sauvegarde indépendante des artefacts de r | RUNTIME | NOT_RUN : supports indépendants et phrase de secours non accessibles sur la devbox | Propriétaire après accord de restauration ; [fiche](../recettes/sauvegarde-independante.md) (`docs/recettes/sauvegarde-independante.md`) |
| Débloquer éventuellement PIV82 après les gates et | DÉCISION (matériel) | Génération 0x82 non approuvée et preuves matérielles non reçues ; tests locaux seulement | Propriétaire : conserver NO-GO ; décision séparée après restauration indépendante et preuve de slot, jamais d'autorisation implicite |
| Intégrer les preuves autorisées au catalogue sécur | RUNTIME | NOT_RUN : déclaration réelle et service de catalogue hors périmètre | Propriétaire et mainteneur catalogue ; [fiche](../recettes/catalogue-conformite.md) (`docs/recettes/catalogue-conformite.md`) |
| P0 | RUNTIME | NOT_RUN : cartes et revue PKI privées indisponibles sur devbox | Propriétaire après accord PIV ; [fiche](../recettes/pki-p0-inventaire.md) (`docs/recettes/pki-p0-inventaire.md`) |
| P1 | RUNTIME | NOT_RUN : labo PKI, CA/CRL et audit réels indisponibles sur devbox | Propriétaire et mainteneur PKI après revue ; [fiche](../recettes/pki-p1-confiance.md) (`docs/recettes/pki-p1-confiance.md`) |
| P2 | RUNTIME | NOT_RUN : carte de test, Vault et attestation matérielle indisponibles ici | Propriétaire après accords séparés ; [fiche](../recettes/pki-p2-chaine.md) (`docs/recettes/pki-p2-chaine.md`) |
| P3 | RUNTIME | NOT_RUN : renouvellement, publication CRL et audit du labo indisponibles ici | Propriétaire et mainteneur PKI ; [fiche](../recettes/pki-p3-cycle-vie.md) (`docs/recettes/pki-p3-cycle-vie.md`) |
| P4 | RUNTIME | NOT_RUN : Vault, cartes et sauvegardes indisponibles ici ; vue nabla-site-alban hors périmètre | Propriétaire et mainteneurs PKI/site après revue ; [fiche](../recettes/pki-p4-reprise.md) (`docs/recettes/pki-p4-reprise.md`) |
| Comparer le résultat avec chacune des deux clés, u | RUNTIME | NOT_RUN : cartes et GnuPG réels absents sur devbox | Propriétaire après accord de lecture ; [fiche](../recettes/gpg-comparaison-paire.md) (`docs/recettes/gpg-comparaison-paire.md`) |

## Item suivant — journaux hôte GPG/PCSC

P0, roadmap GPG ligne 37 : deux fuites de chemins synthétiques reproduites
(homedir GPG et chemins `/srv` / `/mnt` dans les journaux). Le diagnostic
masque désormais tous les chemins absolus et n'interroge plus le homedir
pour l'afficher. La fixture intercepte GPG, gpgconf et systemctl et isole
GNUPGHOME ; aucune lecture hôte réelle dans ces tests.

`AGENT_EXECUTION_MODE=offline python3 -m unittest discover -s tests -p test_gpg_diagnostic_journal.py -v` :
avant FAIL (2), après PASS (6). `bash -n` sur le diagnostic : PASS.
L'expurgation par motifs ne garantit pas la suppression de toute donnée
personnelle dans du texte arbitraire : revue opérateur avant tout partage.

Consolidation : statut et fiche mis à jour, index complété ; même diagnostic,
pas de second collecteur. Priorité aux réceptions P0 et au refus de sorties
sensibles. Aucun problème de performance mesuré, optimisation NOT_RUN ;
coder ne la reprendra que sur lenteur reproduite.

| item | classe | blocage | fiche de recette ou question |
| --- | --- | --- | --- |
| Inspecter systemctl status pcscd.service, journalc | RUNTIME | NOT_RUN : lecture du poste et des journaux réels non autorisée sur devbox | Propriétaire après accord de lecture ; [fiche](../recettes/gpg-journaux-hote.md) (`docs/recettes/gpg-journaux-hote.md`) |

## Item suivant — une seule variable de transport

Code relu : profils séparés, configuration originale intacte, permissions
700/600 et nettoyage ciblé présents. `AGENT_EXECUTION_MODE=offline python3
-m unittest discover -s tests -p test_gpg_transport_one_variable.py -v` :
PASS (3 tests), toutes commandes GPG simulées. Aucun défaut supplémentaire
reproduit, pas de refactoring artificiel. Statut, fiche et index consolidés ;
procédure existante réutilisée, pas d'essai matériel automatique.

| item | classe | blocage | fiche de recette ou question |
| --- | --- | --- | --- |
| Après sauvegarde de scdaemon.conf, tester sur post | RUNTIME | NOT_RUN : sauvegarde privée et essai carte réservés au propriétaire | Propriétaire après accord ; [fiche](../recettes/gpg-transports-isoles.md) (`docs/recettes/gpg-transports-isoles.md`) |

## Item suivant — rollback local

Procédure et scripts relus ; aucun défaut nouveau reproduit. Les tests
`test_managed_pcsc_shared_apply_rollback_contract` et
`test_transactional_reader_port_trial_safety` de
`tests/test_yubikey_keepassxc_diagnostic_contract.py` passent via unittest
(`-k rollback` et `-k transactional_reader`). Portée : syntaxe, aide et
contrats statiques, pas un retour arrière réel. Fiche, index et ligne de
roadmap consolidés ; aucune nouvelle commande de mutation implémentée.

| item | classe | blocage | fiche de recette ou question |
| --- | --- | --- | --- |
| Définir un rollback local documenté et retester gp | RUNTIME | NOT_RUN : configuration privée et restauration réservées au propriétaire | Propriétaire après accord ; [fiche](../recettes/gpg-rollback-local.md) (`docs/recettes/gpg-rollback-local.md`) |

## Item suivant — sous-clés et destinataires

Le diagnostic existant `inspect-pass-gpg-key-readonly.py` ne couvre que le
destinataire racine de pass. Relecture et commande `AGENT_EXECUTION_MODE=offline
python3 -m unittest discover -s tests -p test_pass_gpg_key_readonly.py -v` :
11 tests PASS, données entièrement simulées. Aucun inventaire Git-crypt ou
PostgreSQL déduit de ce résultat. La dépendance est la configuration privée
réelle des consommateurs, pas un choix d'algorithme à inventer ici. Fiche
et ligne roadmap précisent ces limites, sans nouveau collecteur HOME ni
commande de lecture de secrets. Aucun défaut supplémentaire reproduit.

| item | classe | blocage | fiche de recette ou question |
| --- | --- | --- | --- |
| Identifier les sous-clés de signature, de chiffrem | RUNTIME | NOT_RUN : correspondance privée des destinataires et configurations des consommateurs inaccessible | Propriétaire et mainteneur sauvegardes après accord ; [fiche](../recettes/gpg-identites-destinataires.md) (`docs/recettes/gpg-identites-destinataires.md`) |

## Item suivant — prérequis OS proposés à Ansible

P1, première ligne ouverte non parquée de la roadmap Workstation (ligne 19).
Code existant relu et conservé : présence PATH uniquement, aucun binaire
exécuté, statut NO-GO constant, versions réservées au mainteneur OS.
`AGENT_EXECUTION_MODE=offline python3 -m unittest discover -s tests -p
test_os_prerequisites_proposal.py -v` : PASS, 7 tests. Aucun défaut reproduit ;
pas de nouveau collecteur ni d'installation. Statuts et fiche consolidés ;
pas de doublon créé. Priorité de reprise : adoption dans le dépôt OS,
indépendante des réceptions matérielles P0. Optimisation non exécutée :
aucune lenteur observée, reprise par coder uniquement sur mesure utile.

| item | classe | blocage | fiche de recette ou question |
| --- | --- | --- | --- |
| Proposer à Ansible la liste minimale de prérequis  | RUNTIME | NOT_RUN : poste et dépôt OS hors périmètre de la devbox ; versions et adoption non vérifiées | Mainteneur ansible-workstation après revue ; [fiche](../recettes/prerequis-os.md) (`docs/recettes/prerequis-os.md`) |

## Item suivant — sauvegarde privée GPG

P0, roadmap GPG : restauration avant tout transfert de clé. Défaut reproduit
sur le validateur de déclaration : un fichier grossi après `stat` était lu
sans borne et accepté. Lecture limitée à 4097 octets puis refus au-delà de
4096 ; aucun changement du schéma. Test avec métadonnée périmée simulée :
FAIL (code 0), puis PASS (code 1 expurgé). Commande :
`AGENT_EXECUTION_MODE=offline python3 -m unittest discover -s tests -p
test_recovery_backup_attestation.py -v`, 11 PASS. Le cas exploratoire de
JSON imbriqué ne reproduisait pas de rupture et n'est pas conservé.
Consolidation : roadmap de sauvegarde générique mise à jour, fiche GPG
séparée car une attestation générique n'inventorie pas les identités ;
réutilisation du validateur et du runbook, aucun export automatisé ajouté.
Recommandation : recevoir les identités privées et restaurer hors trousseau
actif avant toute décision matérielle. Performance NOT_RUN : robustesse
bornée privilégiée, aucune lenteur mesurée ; coder reprend sur mesure utile.

| item | classe | blocage | fiche de recette ou question |
| --- | --- | --- | --- |
| Réaliser une sauvegarde privée hors ligne de GPG e | RUNTIME | NOT_RUN : identités, secrets et supports privés indisponibles sur devbox | Propriétaire après accords ; [fiche](../recettes/gpg-sauvegarde-privee.md) (`docs/recettes/gpg-sauvegarde-privee.md`) |

## Item suivant — signature et restauration privée

Préflight PostgreSQL relu, cinq tests hermétiques PASS avec Docker simulé
(`test_yubikey_postgres_fixture_recovery.py`). Aucun défaut supplémentaire
reproduit, aucune instance Docker lancée. Statuts consolidés et fiche privée
séparée ; pas de second outil de restauration ni de preuve matérielle déduite.
Priorité : sauvegarde GPG reçue avant signature/déchiffrement privés.

| item | classe | blocage | fiche de recette ou question |
| --- | --- | --- | --- |
| Confirmer git commit -S et git verify-commit, git- | RUNTIME | NOT_RUN : clés, dépôts privés et sauvegardes réelles absents de la devbox | Propriétaire et mainteneur sauvegardes ; [fiche](../recettes/gpg-signature-restauration.md) (`docs/recettes/gpg-signature-restauration.md`) |

## Item suivant — identités de secours

Conception conservatrice documentée : matrice privée par consommateur,
identités actuelles conservées, aucun transfert ni nouveau destinataire.
Comparateur existant relu ; six tests `test_gpg_diagnostic_runs_compare.py`
PASS hors ligne. Pas de défaut reproduit ni de nouveau comparateur. Statut
et index consolidés ; dépendance distincte de la seule présence des cartes.
Priorité : prouver restauration indépendante avant toute mutation.

| item | classe | blocage | fiche de recette ou question |
| --- | --- | --- | --- |
| Concevoir deux identités matérielles utilisables a | RUNTIME | NOT_RUN : cartes et configuration privée des consommateurs absentes | Propriétaire après accords ; [fiche](../recettes/gpg-identites-secours.md) (`docs/recettes/gpg-identites-secours.md`) |

## Item suivant — consommateurs historiques PKI

Inventaire PIV relu : six tests `test_yubikey_piv_slots_readonly.py` PASS,
commandes simulées uniquement. Il ne couvre pas les consommateurs ; matrice
privée et critères préparés, aucun nouveau scan hôte/réseau. Statuts et index
consolidés, inventaire des applications distinct de celui des slots.
Priorité : confirmer le périmètre privé avant toute migration de confiance.

| item | classe | blocage | fiche de recette ou question |
| --- | --- | --- | --- |
| Recenser les consommateurs historiques de la CA PI | RUNTIME | NOT_RUN : configurations privées des applications et certificats historiques indisponibles | Propriétaire et mainteneurs PKI/applications ; [fiche](../recettes/pki-consommateurs-historiques.md) (`docs/recettes/pki-consommateurs-historiques.md`) |

## Réception préparée le 31/12 — fichier CA historique

Le comparateur CSR/certificat existant conserve ses huit tests hors ligne ;
aucun nouveau moteur ni recherche hôte. Comparaison de fichiers publics
préparée séparément : identité publique, validité et restauration distinctes.

| item | classe | blocage | fiche de recette ou question |
| --- | --- | --- | --- |
| Vérifier si un fichier CA historique existe et cor | RUNTIME | NOT_RUN : fichiers publics historiques approuvés et provenance indisponibles | Propriétaire et mainteneur PKI ; [fiche](../recettes/pki-ca-historique.md) (`docs/recettes/pki-ca-historique.md`) |

## Réception préparée le 31/12 — nouvelle racine

Conception bornée complétée dans l'ADR, test rouge puis vert sur les contraintes
de profondeur et retour arrière ; neuf tests de politique hors ligne PASS.

| item | classe | blocage | fiche de recette ou question |
| --- | --- | --- | --- |
| Concevoir une nouvelle CA racine hors ligne avec p | RUNTIME | NOT_RUN : labo et certificats publics approuvés absents | Propriétaire et mainteneur PKI ; [fiche](../recettes/pki-racine-hors-ligne.md) (`docs/recettes/pki-racine-hors-ligne.md`) |

## Réception préparée le 31/12 — sauvegarde et signature PKI

Réutilisation du validateur d'attestation et du runbook existants, tests
hermétiques rejoués ; signature réelle et restauration restent distinctes.

| item | classe | blocage | fiche de recette ou question |
| --- | --- | --- | --- |
| Concevoir des sauvegardes chiffrées et un test de  | RUNTIME | NOT_RUN : sauvegardes et signature privées hors devbox | Propriétaire et mainteneur PKI/sauvegardes ; [fiche](../recettes/pki-sauvegarde-signature.md) (`docs/recettes/pki-sauvegarde-signature.md`) |

## Réception préparée le 31/12 — intermédiaire isolée

Contrôles de politique et chaîne existants conservés ; aucune commande Vault,
aucune infrastructure appliquée. Reprise indépendante explicitée dans la fiche.

| item | classe | blocage | fiche de recette ou question |
| --- | --- | --- | --- |
| Mettre en place une CA intermédiaire Vault/OpenBao | RUNTIME | NOT_RUN : serveur, secrets et labo hors devbox et périmètre client | Mainteneurs PKI/Compose et propriétaire ; [fiche](../recettes/pki-intermediaire-isolee.md) (`docs/recettes/pki-intermediaire-isolee.md`) |

## Réception préparée le 31/12 — identités SSH et secours

Quatre faux accords reproduits puis corrigés : `IdentityFile none` n'est
pas un secours logiciel ; transfert d'agent GitHub activé, absent ou ambigu
refusé. 21 tests de configuration et 14 de signature simulée PASS. Aucun
accès carte ni réseau SSH. Fiche et index consolidés, résultats FIDO2/PIV
séparés, pas de nouvel outil ni migration d'identité. Priorité à la réception
de chaque carte seule puis du secours, sans connexion maîtresse réutilisée.
Performance NOT_RUN : aucune lenteur reproduite ; coder reprend sur mesure utile.

| item | classe | blocage | fiche de recette ou question |
| --- | --- | --- | --- |
| SSH FIDO2/PIV | RUNTIME | NOT_RUN : cartes, identités et cibles privées hors devbox | Propriétaire et mainteneur de chaque cible ; [fiche](../recettes/ssh-identites-secours.md) (`docs/recettes/ssh-identites-secours.md`) |

## Réception préparée le 31/12 — PAM U2F

Quatre tests hermétiques du contrat PAM revérifiés, aucune mutation autorisée.
Fiche matérielle distincte du contrat inter-dépôts ; pas de nouvel outil.

| item | classe | blocage | fiche de recette ou question |
| --- | --- | --- | --- |
| PAM U2F | RUNTIME | NOT_RUN : hôte, cartes et configuration privée absents | Mainteneur ansible-workstation et propriétaire ; [fiche](../recettes/pam-deux-cles.md) (`docs/recettes/pam-deux-cles.md`) |

## Réception préparée le 31/12 — age multi-destinataires

Six tests hermétiques de l'inventaire PIV revérifiés ; collecteur réutilisé,
aucun nouvel outil. Réception distincte de la restauration age/SOPS.

| item | classe | blocage | fiche de recette ou question |
| --- | --- | --- | --- |
| age-plugin-yubikey | RUNTIME | NOT_RUN : cartes et identités privées absentes | Propriétaire ; [fiche](../recettes/age-destinataires-multiples.md) (`docs/recettes/age-destinataires-multiples.md`) |

## Réception préparée le 31/12 — GNOME Keyring

Étude sans automatisation : login FIDO2 et secret du trousseau indépendants.
Déverrouillage manuel conservé, aucune modification PAM ni nouveau service.

| item | classe | blocage | fiche de recette ou question |
| --- | --- | --- | --- |
| GNOME Keyring | RUNTIME | NOT_RUN : session graphique et trousseau privés hors devbox | Propriétaire et mainteneur ansible-workstation ; [fiche](../recettes/gnome-keyring-independant.md) (`docs/recettes/gnome-keyring-independant.md`) |

## Réception préparée le 31/12 — allocation PIV82

Plan existant réutilisé, dix tests hermétiques revérifiés. Lecture matérielle
séparée de la génération, seule cette dernière est une décision réservée.
Aucune version installée ni opération du plan exécutée sur carte.

| item | classe | blocage | fiche de recette ou question |
| --- | --- | --- | --- |
| 82 | RUNTIME | NOT_RUN : état actuel de la carte absent ; génération séparée dans PIV82-ALLOCATION | Propriétaire ; [fiche](../recettes/piv82-premiere-identite.md) (`docs/recettes/piv82-premiere-identite.md`) |
