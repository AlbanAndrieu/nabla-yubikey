# Passe roadmap du 20 décembre 2026 — lots 5 et 8

## Pourquoi

Lot 5 « protocole matériel », P1, `docs/roadmap.md` : ne pas annoncer un
inventaire sain quand les compteurs d'essais OpenPGP ou PIV sont illisibles.
Le code autorisé reste hors ligne : aucune commande YubiKey réelle,
aucun PIN, secret, NFS ou déploiement.

## Correction et preuves

Le parseur OpenPGP acceptait un préfixe numérique suivi de texte. Les
parseurs OpenPGP/PIV ne comptaient que les lignes valides et ignoraient un
second champ illisible. Six scénarios synthétiques ont produit `GO` au
lieu de `NO-GO` avant correction. Le lecteur partagé exige maintenant un
champ unique et une valeur entièrement reconnue ; les formats PIV entier
et `restant/total` restent acceptés.

Commandes ciblées, avec `AGENT_EXECUTION_MODE=offline` :

- `python3 -m unittest discover -s tests -p 'test_yubikey_applets_readonly.py' -v` :
  avant FAIL (six sous-cas), après PASS (16 tests).
- `python3 -m unittest discover -s tests -p 'test_yubikey_piv82_*py' -q` :
  PASS (27 tests), présence/absence simulée et refus de mutation conservés.
- `python3 -m unittest discover -s tests -p 'test_yubikey_piv_slots_readonly.py' -q` :
  PASS (6 tests).
- `git diff --check` : PASS avant commit.

Ces preuves sont des tests hermétiques (données simulées, sans matériel).
Le statut `GO` d'une fixture ne démontre ni restauration, ni présence
physique, ni interchangeabilité. L'absence d'un certificat dans un
inventaire PIV ne démontre pas que le slot 0x82 est vide.

## Consolidation

- Statuts/preuves : lot 5 mis à jour dans la file priorisée ; constats
  physiques de novembre gardés comme historiques, réception courante NOT_RUN.
- Doublons/obsolètes : aucune nouvelle sonde ; mutualisation locale du
  lecteur de compteurs existant. Corrections Compose du 19/12 distinguées
  du travail de cette passe, sans réécriture des autres lots.
- Priorités : conserver les réceptions P0 des lots 0, 0b, 3 et 4 avant toute
  mutation ; réception P1 du lot 5 seulement après autorisation de lecture.
  Pas d'optimisation de performance : aucun problème mesuré, priorité à la
  justesse ; mesure de performance NOT_RUN, reprise par coder uniquement
  si un besoin mesurable apparaît sur cet item.

## Réceptions et décisions restantes

| item | classe | blocage | question ou commande de réception |
| --- | --- | --- | --- |
| 5 — protocole matériel | RUNTIME | NOT_RUN : aucune YubiKey ou lecture matérielle autorisée sur la devbox | Propriétaire sur Workstation, après accord de lecture : `just applets-readonly` successivement avec chaque clé seule. Vérifier `status` dans le JSON, le code 0 signifie seulement rapport émis. Pour PIV, `just piv-slots-readonly <série-locale>` après accord explicite ; ne pas publier série ou sortie brute. Suivre le runbook d'inventaire et la procédure PIV82 existante pour confirmer séparément l'état de 0x82, sans écrire sur la carte ; [fiche de réception](../recettes/lot-5-protocole-materiel.md) (`docs/recettes/lot-5-protocole-materiel.md`) |

Les arbitrages des autres lots restent dans le runbook du 19/12 ; aucun
nouvel accord matériel n'est donné par cette PR. Responsable des
réceptions : propriétaire, déclencheur : revue de la Draft et accord
explicite sur Workstation.

## Item suivant : lot 0 — déverrouillage Vaultwarden

Objectif P0 : utiliser `pass` (chiffrement OpenPGP des mots de passe) pour
Vaultwarden avec chaque carte seule. Diagnostic et tests existants relus ;
`AGENT_EXECUTION_MODE=offline python3 -m unittest discover -s tests -p 'test_pass_gpg_key_readonly.py' -q` :
11 tests PASS. Identifiants invalides, configurations multiples, références
locales ambiguës et sorties sensibles sont refusés ou expurgés ; aucun
appel réel GnuPG. Aucun défaut supplémentaire reproduit ; pas de nouveau
code artificiel pour une réception externe.

| item | classe | blocage | question ou commande de réception |
| --- | --- | --- | --- |
| 0 — déverrouillage Vaultwarden par YubiKey | RUNTIME | NOT_RUN : pas de carte, coffre ou accès GnuPG réel autorisé ici ; une référence locale ne prouve pas la présence physique ni la restauration | Propriétaire après accord de lecture sur Workstation : `just yubikey-pass-key-readonly`, puis preuves de sauvegarde restaurable et de fonctionnement des deux cartes seules selon `openpgp-sous-cle.md` ; aucune écriture implicite ; [fiche de réception](../recettes/lot-0-vaultwarden.md) (`docs/recettes/lot-0-vaultwarden.md`) |

## Item suivant : lot 0b — interchangeabilité

Objectif P0 : chacune des deux clés doit suffire seule. Contrats existants
relus puis `AGENT_EXECUTION_MODE=offline just yubikey-backup-five-test` :
10 tests PASS, cinq volets en `NO-GO` / `NOT_VERIFIED`, matériel simulé
opt-in et bloqué sur défaut hôte. Aucun nouveau défaut reproduit, aucune
interchangeabilité réelle déduite des fixtures.

| item | classe | blocage | question ou commande de réception |
| --- | --- | --- | --- |
| 0b — paire de YubiKey interchangeables | RUNTIME | NOT_RUN : inscriptions FIDO2, authentifications, coffres et cartes hors périmètre de la devbox | Propriétaire : contrôler la liste des deux clés par site puis chacune seule selon `vaultwarden-webauthn.md` et `ssh-fido2.md` ; conserver les secours avant toute suppression ; [fiche de réception](../recettes/lot-0b-interchangeabilite.md) (`docs/recettes/lot-0b-interchangeabilite.md`) |
| 0b — paire de YubiKey interchangeables | DÉCISION | Suppression de copie NAS, OTP et OATH exigent des accords distincts | Propriétaire : arbitrer les points 3, 8 et 10 de « Paire de YubiKey » après preuve de secours indépendant ; aucune mutation implicite |

## Item suivant : lot 3 — récupération age/SOPS

Objectif P0 : deux copies indépendantes et restauration isolée. Validateur
d'attestation relu, correctif des doublons JSON du 19/12 conservé.
`AGENT_EXECUTION_MODE=offline python3 -m unittest discover -s tests -p 'test_recovery_backup_attestation.py' -q` :
9 tests PASS ; refus des booléens ambigus, champs étrangers, dates invalides
et doublons. Aucun nouveau défaut reproduit. L'attestation est une
déclaration humaine, pas une preuve autonome de restauration.

| item | classe | blocage | question ou commande de réception |
| --- | --- | --- | --- |
| 3 — récupération age/SOPS | RUNTIME | NOT_RUN : supports USB/hors NAS et secrets indisponibles ici, restauration réelle non exécutée | Propriétaire : restauration isolée depuis chaque support indépendant, puis `just recovery-backup-attestation <fichier.json>` avec booléens/date expurgés selon `pki-recovery-vault-yubikey.md` ; ne publier aucun secret ; [fiche de réception](../recettes/lot-3-recuperation-age-sops.md) (`docs/recettes/lot-3-recuperation-age-sops.md`) |

## Item suivant : lot 4 — escrow USB/NFS

Objectif P0 : contrôler les permissions et éviter l'écrasement des copies
de secours. Contrats relus et rejoués avec `AGENT_EXECUTION_MODE=offline` :
`python3 -m unittest discover -s tests -p 'test_usb_identity_backup_nfs4_acl.py' -q`
(11 tests PASS) et `python3 -m unittest discover -s tests -p 'test_yubikey_escrow_nfs_copy.py' -q`
(12 tests PASS). Les fixtures synthétiques couvrent refus d'écrasement,
courses de publication, permissions et cible NFS incorrecte. Aucun accès
SSH/NFS réel, aucune archive réelle consultée, aucun défaut supplémentaire
reproduit.

| item | classe | blocage | question ou commande de réception |
| --- | --- | --- | --- |
| 4 — escrow USB/NFS | RUNTIME | NOT_RUN : USB, montage NFS réel, permissions effectives et restauration indisponibles sur la devbox | Propriétaire après accord de lecture sur Workstation : `just yubikey-escrow-usb-status`, puis `just yubikey-escrow-usb-identity-check` si support accessible ; contrôle serveur avec le mainteneur Compose, restauration isolée séparée, aucune écriture implicite ; [fiche de réception](../recettes/lot-4-escrow-usb-nfs.md) (`docs/recettes/lot-4-escrow-usb-nfs.md`) |


## Reprise : lot 8 — intégration dans Compose

Objectif P2 (`docs/roadmap.md:55`) : comparer le contrat public avant de
choisir une révision figée pour un consommateur Compose. Le comparateur
statique annonçait `SCHEMA_MATCH` pour une coroutine (`async def`) ou un
générateur (`yield`, `yield from`), alors que leur appel ne renvoie pas
directement le dictionnaire annoncé. Trois faux accords reproduits avec
fixtures synthétiques avant correction, puis refusés en `NO-GO` /
`SNAPSHOT_SOURCE_UNREADABLE`. Aucun script inspecté n'est exécuté.

Commande ciblée :
`AGENT_EXECUTION_MODE=offline python3 -m unittest discover -s tests -p test_compose_contract_parity.py -v`.
Avant : FAIL (trois sous-cas). Après : PASS (8 tests). `git diff --check` : PASS.
Les accords de champs normaux restent acceptés ; `runtime_parity_verified`
reste faux dans tous les cas. Le parcours conservateur de l'arbre syntaxique
refuse aussi les `yield` imbriqués : pas de promesse de parité d'exécution.

Consolidation : ligne du lot 8 actualisée ; correctif historique du 19/12
conservé et distinct. Pas de nouveau comparateur, wrapper ou dépendance.
Priorité aux réceptions P0 existantes avant intégration P2. Performance
NOT_RUN : aucun problème mesuré, amélioration de robustesse uniquement ;
coder reprendra une optimisation seulement sur lenteur reproduite.

| item | classe | blocage | question ou commande de réception |
| --- | --- | --- | --- |
| 8 — intégration dans Compose | DÉCISION | Choix de la révision figée et du consommateur Compose non approuvé ; aucun submodule automatique autorisé | Propriétaire après revue de cette Draft : choisir le SHA testé et le consommateur ; mainteneur Compose pour la modification dans son dépôt |
| 8 — intégration dans Compose | RUNTIME | NOT_RUN : checkout Compose de référence absent sur cette devbox ; le cutover historique a supprimé les anciennes copies, aucune parité réelle déduite des fixtures | Mainteneur Compose : fournir une référence locale revue contenant le contrat à comparer, puis `COMPOSE_ROOT=<checkout-revu> just compose-contract` ; `just parity-tests` seulement si la source historique attendue existe ; choisir le contrat du consommateur actuel séparément ; [fiche de réception](../recettes/lot-8-contrat-compose.md) (`docs/recettes/lot-8-contrat-compose.md`) |


## Item suivant : responsable unique des diagnostics

Objectif P0 (`docs/roadmap-workstation-yubikey.md`) : garder un seul dépôt
responsable du client matériel, sans écriture automatique. Contrat existant
relu et rejoué : `AGENT_EXECUTION_MODE=offline python3 -m unittest discover
-s tests -p test_single_diagnostic_owner.py -v` : 4 tests PASS. Recettes,
chemins et absence de commande matérielle hors du répertoire propriétaire
contrôlés ; aucun défaut reproduit, aucun code artificiel ajouté.

Réconciliation des annonces obsolètes « extraction non réalisée / PR #1
Draft » : GitHub confirme #1 fusionnée le 02/11 et Compose #317 le 01/11.
L'historique reste daté et renvoie à la roadmap active ; pas de nouvelle
migration revendiquée.

| item | classe | blocage | question ou commande de réception |
| --- | --- | --- | --- |
| Maintenir un seul owner pour les diagnostics OTP2, | RUNTIME | NOT_RUN : intégration Ansible hors des dépôts autorisés, aucune inspection de son exécution | Mainteneur ansible-workstation : vérifier l'absence de diagnostics matériels dupliqués et l'adoption du dépôt dédié ; déclencheur : revue de la migration historique, sans mutation ni transfert de secret ; [fiche de réception](../recettes/responsable-diagnostics.md) (`docs/recettes/responsable-diagnostics.md`) |


## Item suivant : contrat PAM inter-dépôts

Objectif P0 : ne pas modifier la configuration d'authentification PAM
(Pluggable Authentication Modules) depuis le client YubiKey. Contrat et
sources relus ; `AGENT_EXECUTION_MODE=offline python3 -m unittest discover
-s tests -p test_pam_contract.py -v` : 4 tests PASS. Les cas négatifs de
mutation sont détectés, `pam_fallback` reste `NOT_VERIFIED`. Aucun défaut
supplémentaire reproduit, aucun accès à `/etc/pam.d` réel. La ligne de
roadmap reprend cette preuve locale sans certifier le système externe.

| item | classe | blocage | question ou commande de réception |
| --- | --- | --- | --- |
| Contrat inter-dépôts pour PAM / dépendances YubiKe | RUNTIME | NOT_RUN : audit PAM Workstation et dépôt Ansible hors périmètre, aucune configuration système réelle consultée | Mainteneur ansible-workstation et propriétaire : audit PAM en lecture seule après accord explicite et preuve du secours d'authentification ; aucune activation PAM autorisée par ces tests ; [fiche de réception](../recettes/contrat-pam.md) (`docs/recettes/contrat-pam.md`) |


## Item suivant : préflight GPG harmonisé

Objectif P1 : contrôle préalable en lecture seule, sans accès à la carte.
Script, recette et runbook relus ; commande ciblée :
`AGENT_EXECUTION_MODE=offline python3 -m unittest discover -s tests -p test_yubikey_keepassxc_diagnostic_contract.py -k gpg_smartcard -v` :
2 tests PASS. Les modes défaut, `--readonly` et `--host-only` sont rejoués
avec faux exécutables GPG/PCSC ; aucun appel carte (`SCD`, `card-status`,
ykman, pcsc_scan). Pas de défaut reproduit ni nouveau code nécessaire.
Le runbook actif utilise déjà `--readonly` ; `--check` reste un opt-in
matériel distinct, non autorisé par cette passe.

| item | classe | blocage | question ou commande de réception |
| --- | --- | --- | --- |
| Harmoniser les commandes de préflight YubiKey dans | RUNTIME | NOT_RUN : configuration GPG/PCSC de la Workstation non accessible ici ; tests de commandes simulées uniquement | Propriétaire après accord de lecture hôte : `bash scripts/workstation/diagnose-gpg-smartcard.sh --readonly` ; ne pas publier la sortie brute, aucun `--check` ni accès carte implicite ; [fiche de réception](../recettes/preflight-gpg.md) (`docs/recettes/preflight-gpg.md`) |


## Item suivant : prérequis OS pour Ansible

Objectif P1 : proposer une matrice de paquets sans installation implicite.
Collecteur et tests relus ; `AGENT_EXECUTION_MODE=offline python3 -m unittest
discover -s tests -p test_os_prerequisites_proposal.py -v` : 7 tests PASS.
Présence PATH seulement, aucun sous-processus, installation ou interrogation
de version ; une commande trouvée reste `FOUND_UNVERIFIED`, statut `NO-GO`.
Aucun défaut reproduit ; versions volontairement laissées au propriétaire OS.
La roadmap distingue désormais cette revérification de l'adoption externe.

| item | classe | blocage | question ou commande de réception |
| --- | --- | --- | --- |
| Proposer à Ansible la liste minimale de prérequis  | DÉCISION | Adoption et versions non approuvées dans ansible-workstation, dépôt hors périmètre | Mainteneur ansible-workstation après revue de la matrice : choisir les versions et leur installation dans son propre dépôt ; propriétaire sur Workstation : `just os-prerequisites-proposal` après accord de lecture, aucune installation automatique |

## Passe de réception — fiches structurées

Cette passe part de master `48ef13a` (PR #25 fusionnée) : les correctifs de
compteurs et de contrat Compose ci-dessus sont historiques, pas de nouvelles
réalisations. Le contrôle prioritaire RECETTES signalait neuf lignes RUNTIME
sans fiche ; les neuf restent utiles, aucune n'est ACCEPTED.

- Statuts/preuves : neuf fiches avec préconditions, responsable, commandes,
  critères et reçu NOT_RUN ; [index de réception](../roadmap-recettage.md)
  relié en tête de roadmap. Aucun diagnostic hôte lancé.
- Doublons/obsolètes : runbooks existants référencés plutôt que copiés ;
  accords de mutation séparés des lectures et authentifications.
- Priorités : lots 0, 0b, 3, 4 et contrats P0 avant inventaire P1 et Compose P2.
- Contrat documentaire : trois tests initialement FAIL (fiches, index et lien
  absents), puis PASS après ajout ; liens locaux et neuf correspondances vérifiés.
- Performance NOT_RUN : item documentaire, aucune lenteur reproduite ni
  optimisation utile ; coder reprendra seulement sur mesure d'un défaut.

Les réceptions restent au responsable de chaque fiche, après revue et accord
explicite ; les décisions de mutation des tableaux précédents sont inchangées.

## Item suivant — sauvegarde indépendante

P1, roadmap Workstation : le validateur convertissait un entier JSON en date
et acceptait dates compactes ou ISO par semaine. Trois faux accords reproduits
avec `python3 -m unittest discover -s tests -p test_recovery_backup_attestation.py -q` ;
après contrôle du type chaîne et de la forme calendaire canonique, 10 tests PASS.
Aucun secret ni restauration réelle consulté. Fiche supplémentaire indexée ;
lot 3 référencé sans recopier sa procédure. Priorité aux preuves de secours P0.

| item | classe | blocage | fiche de recette ou question |
| --- | --- | --- | --- |
| Définir sauvegarde indépendante des artefacts de r | RUNTIME | NOT_RUN : supports indépendants et phrase de secours non accessibles sur la devbox | Propriétaire après accord de restauration ; [fiche](../recettes/sauvegarde-independante.md) (`docs/recettes/sauvegarde-independante.md`) |

## Item suivant — décision PIV82

P2, roadmap Workstation : préparation relue et 7 tests de
`test_yubikey_piv82_readiness_report.py` PASS hors ligne. Même avec une chaîne
F9 simulée valide, `status=NO-GO`, `piv82=NOT_VERIFIED` et
`hardware_mutation_authorized=false` sont conservés. Aucun défaut reproduit,
aucune génération ajoutée ni essai carte. La mutation requiert une décision
matérielle distincte après preuves des sauvegardes ; ce n'est pas une recette
réalisable par coder. Pas de refactoring artificiel sur ce rapport court.

| item | classe | blocage | fiche de recette ou question |
| --- | --- | --- | --- |
| Débloquer éventuellement PIV82 après les gates et | DÉCISION (matériel) | Génération 0x82 non approuvée et preuves matérielles non reçues ; tests locaux seulement | Propriétaire : conserver NO-GO ; décision séparée après restauration indépendante et preuve de slot, jamais d'autorisation implicite |

## Item suivant — catalogue de conformité

P2 : trois exceptions sur facteur de forme structuré et quatre faux accords
(dates ambiguës ou doublon contradictoire) reproduits. Contrôle du type,
date canonique et refus de doublons ajoutés sans nouvelle dépendance.
`python3 -m unittest discover -s tests -p test_compliance_catalog_entry.py -q` :
avant FAIL (4 échecs, 3 erreurs), après PASS (9 tests). Les déclarations valides
et booléens faux gardent leur sens ; aucune preuve matérielle inférée.
Roadmap et index consolidés, fiche sans identité de carte ; pas de nouvelle
sonde ni optimisation sans mesure. Performance NOT_RUN, aucun besoin reproduit.

| item | classe | blocage | fiche de recette ou question |
| --- | --- | --- | --- |
| Intégrer les preuves autorisées au catalogue sécur | RUNTIME | NOT_RUN : déclaration réelle et service de catalogue hors périmètre | Propriétaire et mainteneur catalogue ; [fiche](../recettes/catalogue-conformite.md) (`docs/recettes/catalogue-conformite.md`) |

## Item suivant — P0 inventaire PKI

Code et contrat relus : 6 tests `test_yubikey_piv_slots_readonly.py` PASS,
24 slots couverts, refus de mauvaise identité et de commande d'écriture,
absence des noms/empreintes synthétiques en sortie. Aucun accès réel ni
défaut supplémentaire reproduit. La sortie brute comporte la série et ne
doit pas être publiée. Fiche ajoutée, portée SAN/EKU et CRL explicitement
non couverte ; les références de roadmap distinguent inventaire et revue PKI.
Aucune nouvelle sonde ni extension aux données identifiantes.

| item | classe | blocage | fiche de recette ou question |
| --- | --- | --- | --- |
| P0 | RUNTIME | NOT_RUN : cartes et revue PKI privées indisponibles sur devbox | Propriétaire après accord PIV ; [fiche](../recettes/pki-p0-inventaire.md) (`docs/recettes/pki-p0-inventaire.md`) |


## Passe du 21 décembre — P1 confiance PKI

Premier item non parqué, `docs/roadmap-vault-pki.md:25` : empêcher une
politique contradictoire de déclarer à tort une confiance PKI conforme.
Quatre doublons JSON contradictoires donnaient `PKI_TRUST_POLICY_OK` ;
deux EKU structurés provoquaient une exception non maîtrisée. Refus des
doublons dès le décodage et contrôle des types avant déduplication.

`AGENT_EXECUTION_MODE=offline python3 -m unittest discover -s tests -p test_pki_trust_policy.py -v` :
avant FAIL (4 échecs, 2 erreurs), après PASS (8 tests). Aucun matériel,
Vault ou réseau appelé. Le choix réversible conserve l'ADR PROPOSED et
son schéma fermé, sans élargissement des usages autorisés.

Consolidation : statuts P1 et fiche indexée ; anciennes réalisations P2–P4
conservées comme historiques ; une seule procédure de confiance, pas de
validateur concurrent. Priorité à la chaîne/CRL du labo avant déploiement.
Robustesse améliorée, performance NOT_RUN : aucune lenteur observée,
optimisation à reprendre par coder seulement si un défaut mesurable apparaît.

| item | classe | blocage | fiche de recette ou question |
| --- | --- | --- | --- |
| P1 | RUNTIME | NOT_RUN : labo PKI, CA/CRL et audit réels indisponibles sur devbox | Propriétaire et mainteneur PKI après revue ; [fiche](../recettes/pki-p1-confiance.md) (`docs/recettes/pki-p1-confiance.md`) |


## Item suivant du 21 décembre — P2 chaîne CSR / certificat

Le contrôle acceptait clientAuth accompagné de serverAuth, contraire à
l'ADR P1. Un certificat de test jetable a reproduit ce faux accord.
Les usages étendus sont maintenant comparés exactement à la liste P1.
`AGENT_EXECUTION_MODE=offline python3 -m unittest discover -s tests -p test_piv_csr_cert_chain.py -v` :
avant FAIL (1), après PASS (8 tests). CSR, CA et clés entièrement synthétiques,
aucune carte ni requête Vault. Ligne P2 et index consolidés, pas de procédure
de mutation ajoutée ; priorité à la réception P1 avant essai P2 matériel.
Pas de refactoring supplémentaire utile ni de mesure de performance.

| item | classe | blocage | fiche de recette ou question |
| --- | --- | --- | --- |
| P2 | RUNTIME | NOT_RUN : carte de test, Vault et attestation matérielle indisponibles ici | Propriétaire après accords séparés ; [fiche](../recettes/pki-p2-chaine.md) (`docs/recettes/pki-p2-chaine.md`) |


## Item suivant du 21 décembre — P3 cycle de vie

Un nom contenant « revoked » produisait REVOKED même après une vérification
réussie ; une erreur d'exécution OpenSSL produisait EXPIRED. Deux échecs
reproduits avant correction. Les codes structurés de vérification remplacent
la recherche de mots dans le sujet ; une erreur d'exécution reste illisible.
`AGENT_EXECUTION_MODE=offline python3 -m unittest discover -s tests -p test_piv_cert_lifecycle.py -v` :
avant FAIL (2), après PASS (7 tests). La révocation cryptographique synthétique
reste testée, aucune CRL réelle publiée. Statut, index et fiche consolidés ;
aucun ordonnanceur concurrent ni optimisation sans mesure ajoutés.

| item | classe | blocage | fiche de recette ou question |
| --- | --- | --- | --- |
| P3 | RUNTIME | NOT_RUN : renouvellement, publication CRL et audit du labo indisponibles ici | Propriétaire et mainteneur PKI ; [fiche](../recettes/pki-p3-cycle-vie.md) (`docs/recettes/pki-p3-cycle-vie.md`) |


## Item suivant du 21 décembre — P4 reprise PKI

Code existant relu, cinq scénarios et garde-fous présents.
`AGENT_EXECUTION_MODE=offline python3 -m unittest discover -s tests -p test_pki_recovery_runbook.py -v` :
PASS (6 tests) ; `just pki-recovery-runbook` : PKI_RECOVERY_RUNBOOK_OK.
Reprise du 22/12 (sauvegarde `2d5898d7`, commit `8be7830`) : le contrôle
acceptait `NOT_DONE`, `UNDONE`, `DONE_UNKNOWN` et `NOT_RUN_EXTRA` ; il exige
désormais « Exercice : NOT_RUN|DONE » entier. Avant FAIL (4 sous-cas), après PASS (7 tests).
Fiche et ligne P4 consolidées ; procédures existantes liées, pas dupliquées.
Pas de refactoring artificiel ; performance NOT_RUN, aucune lenteur constatée.

| item | classe | blocage | fiche de recette ou question |
| --- | --- | --- | --- |
| P4 | RUNTIME | NOT_RUN : Vault, cartes et sauvegardes indisponibles ici ; vue nabla-site-alban hors périmètre | Propriétaire et mainteneurs PKI/site après revue ; [fiche](../recettes/pki-p4-reprise.md) (`docs/recettes/pki-p4-reprise.md`) |


## Item suivant du 21 décembre — comparaison GPG de la paire

P0 : trois faux accords reproduits sur verdict positif suffixé, répété ou
contradictoire. Le comparateur exige maintenant un verdict exact unique et
refuse un verdict d'absence. `AGENT_EXECUTION_MODE=offline python3 -m unittest
discover -s tests -p test_gpg_diagnostic_runs_compare.py -v` : avant FAIL
(3 sous-cas), après PASS (6 tests). Uniquement fichiers synthétiques, aucun
GnuPG réel. Ligne de roadmap, fiche et index consolidés ; comparaison réutilisée,
pas de diagnostic concurrent. Performance NOT_RUN, aucun besoin mesuré.

| item | classe | blocage | fiche de recette ou question |
| --- | --- | --- | --- |
| Comparer le résultat avec chacune des deux clés, u | RUNTIME | NOT_RUN : cartes et GnuPG réels absents sur devbox | Propriétaire après accord de lecture ; [fiche](../recettes/gpg-comparaison-paire.md) (`docs/recettes/gpg-comparaison-paire.md`) |


## Passe du 24 décembre — P0 journaux GPG et services

Premier item ouvert non parqué dans la roadmap GPG : inspection pcscd,
gpg-agent et lecteurs. Cinq fuites synthétiques reproduites (chemin hors home,
IPv6, série alphanumérique, texte libre et séquence de terminal). Remplacement
du masquage partiel par quatre catégories fermées ; cinq dernières occurrences
au plus, compteur conservé. Le chemin GnuPG n'est plus affiché non plus.
Tests hermétiques : gpg, gpgconf, systemctl et journalctl simulés ; aucun accès
hôte ou carte. `test_gpg_diagnostic_journal.py` : avant FAIL (5 sous-cas), après
PASS (9 tests) ; `bash -n` PASS. Fiche indexée et ligne P0 consolidée.
Les réalisations PKI/comparaison déjà sur master ne sont pas celles de cette passe.
Aucun diagnostic concurrent ajouté ; priorité à la réception P0 sur Workstation.
Performance NOT_RUN : aucune lenteur reproduite ; coder reprendra si mesurée.

| item | classe | blocage | fiche de recette ou question |
| --- | --- | --- | --- |
| Inspecter systemctl status pcscd.service, journalc | RUNTIME | NOT_RUN : services et lecteurs Workstation indisponibles sur devbox | Propriétaire après accord de lecture ; [fiche](../recettes/gpg-journaux-services.md) (`docs/recettes/gpg-journaux-services.md`) |


## Item suivant du 24 décembre — transports GPG

Deux erreurs reproduites : les profils pouvaient se chevaucher et un arrêt
en échec n'interrompait pas la comparaison. Arrêt borné de l'agent jetable
avant chaque profil suivant ; aucune action sur l'agent principal.
`test_gpg_transport_one_variable.py` : avant FAIL (2), après PASS (5 tests),
`bash -n` PASS. Aucun service réel arrêté : commandes entièrement simulées.
Ligne P0, index et fiche consolidés ; une seule procédure de comparaison.
Pas d'optimisation sans mesure ; priorité à la réception matérielle séparée.

| item | classe | blocage | fiche de recette ou question |
| --- | --- | --- | --- |
| Après sauvegarde de scdaemon.conf, tester sur post | RUNTIME | NOT_RUN : carte et PC/SC Workstation absents de la devbox | Propriétaire après accord matériel ; [fiche](../recettes/gpg-transports-isoles.md) (`docs/recettes/gpg-transports-isoles.md`) |


## Item suivant du 24 décembre — rollback GPG local

Code existant relu, sans duplication de procédure : rollback géré refuse
les dérives et compare la baseline ; vérification carte distincte nécessaire.
`test_yubikey_keepassxc_diagnostic_contract.py` : PASS (41 tests), dont les
contrats du rollback géré, du test transactionnel et du profil partagé.
Ces tests de contrats ne valent pas restauration réelle. Fiche et index liés,
ligne P0 consolidée ; pas de mutation matérielle ni de correctif artificiel.

| item | classe | blocage | fiche de recette ou question |
| --- | --- | --- | --- |
| Définir un rollback local documenté et retester gp | RUNTIME | NOT_RUN : configuration, sauvegarde et carte privées absentes ; accord de restauration locale requis | Propriétaire ; [fiche](../recettes/gpg-rollback-local.md) (`docs/recettes/gpg-rollback-local.md`) |


## Item suivant du 24 décembre — sous-clés et destinataires

Diagnostic pass relu : `test_pass_gpg_key_readonly.py` PASS (11 tests).
Il refuse ambiguïtés et ne publie pas les identifiants ; couverture limitée
à pass, pas de succès inventé pour Git-crypt/PostgreSQL. L'inventaire des
métadonnées publiques et configurations exactes nécessite la Workstation
et le mainteneur des sauvegardes ; pas de nouvelle lecture de secrets codée.
Fiche, index et ligne P0 consolidés ; conserver un diagnostic unique.

| item | classe | blocage | fiche de recette ou question |
| --- | --- | --- | --- |
| Identifier les sous-clés de signature, de chiffrem | RUNTIME | NOT_RUN : métadonnées publiques et configurations réelles absentes de la devbox | Propriétaire et mainteneur sauvegardes ; [fiche](../recettes/gpg-destinataires.md) (`docs/recettes/gpg-destinataires.md`) |


## Item suivant du 24 décembre — sauvegarde privée GPG

Runbook et attestation existants relus, pas de nouveau code d'export secret.
`test_recovery_backup_attestation.py` : PASS (10 tests) ; limites déclaratives
rappelées. Réception GPG distincte de la récupération age/SOPS, liée à la
procédure existante sans duplication ni permission implicite de keytocard.
Fiche, index et ligne P0 consolidés ; matériel et secrets restent privés.

| item | classe | blocage | fiche de recette ou question |
| --- | --- | --- | --- |
| Réaliser une sauvegarde privée hors ligne de GPG e | RUNTIME | NOT_RUN : secrets et supports indépendants réservés au propriétaire | Propriétaire après accord de restauration ; [fiche](../recettes/gpg-sauvegarde-restauration.md) (`docs/recettes/gpg-sauvegarde-restauration.md`) |
