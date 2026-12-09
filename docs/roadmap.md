# Roadmap — extraction YubiKey / age / SOPS (30 octobre 2026)

> Réconciliation mise à jour le 2026-12-09 (master 31ea129 ; CI master : aucune exécution ni statut observé, `gh run list` vide, statut combiné `pending`, aucun `.github/workflows` dans le dépôt ; non vérifiée)

> **Source de vérité cible :** `nabla-yubikey`. Cette roadmap suit uniquement le code client et les procédures matérielles. L'infrastructure NFS/ZFS et les exports appartiennent à `nabla-compose` ; les dépendances Ubuntu à `ansible-workstation`. Le dépôt public ne contient aucun secret. **Aucune opération sur la carte n'est autorisée par ce document.**

## État vérifié dans Git

- Dépôt dédié créé ; PR [#1](https://github.com/AlbanAndrieu/nabla-yubikey/pull/1) **fusionnée** dans `master` ; cutover Compose [#317](https://github.com/AlbanAndrieu/nabla-compose/pull/317) **fusionné le 01/11** (copies migrées retirées de Compose).
- **Lot 1 importé dans cette PR** : `inspect-yubikey-dependencies-readonly.py` et ses tests hermétiques ; aucun accès smartcard, aucune modification système. Le `justfile` contient `test`, `dependencies-readonly`, `ssh-fido2-readonly`, `applets-readonly`, `keepassxc-readonly` et `check` (tout).
- `nabla-compose` [PR #295](https://github.com/AlbanAndrieu/nabla-compose/pull/295) **fusionnée** : les anciennes recettes et scripts YubiKey restent la référence temporaire jusqu'à parité documentée.
- Les prérequis OS sont déjà traités par `ansible-workstation` ; ne pas réintroduire de tâches PAM globales.
- **31/10** : clé SSH FIDO2 résidente générée sur décision explicite et signature via `gcr-ssh-agent` PASS ; procédure et piège askpass/Wayland dans le [runbook SSH FIDO2](runbooks/ssh-fido2.md). Clé publique ajoutée sur GitHub (push PASS, PIN demandé) ; commits signés OpenPGP « Verified ». truenas/pfsense restent sur `id_ed25519`, sans transfert d'agent. Sonde `just ssh-fido2-readonly` : **GO**.
- **03/11, secondaire seule, sans PIN ni toucher** :
  - `just test` : 576 OK. Le test de parité Compose est sauté faute de copie dans Compose depuis #317 ; il passe (3/3) avec `COMPOSE_ROOT` pointé sur l'export `bbb677b7^`, et `compose-contract` donne `SCHEMA_MATCH`.
  - Sondes `ssh-fido2`, `applets` et `keepassxc` : **GO**.
  - Panne SSH `agent refused operation` : `gcr-ssh-agent` avait démarré sans `WAYLAND_DISPLAY`. Correctif dans `environment.d` ([runbook](runbooks/ssh-fido2.md)) ; la sonde lit désormais l'environnement de l'agent (`AGENT_STARTED_WITHOUT_DISPLAY`).
  - TrueNAS refuse les deux clés `_sk` et accepte `id_ed25519` (test avec les clés publiques seules, sans agent).
  - **PIN FIDO2** : 6 PIN refusés via les fenêtres de l'agent (voir [runbook](runbooks/ssh-fido2.md#saisie-du-pin)). Secondaire remise à 8 par `ykman fido access verify-pin` en terminal ; principale remise à 8 le 04/11 par `ykman --device <série> fido access verify-pin` (les deux clés branchées) : **8/8 sur les deux**.
- **31/10, déverrouillage Vaultwarden** : `bw unlock` exige encore le mot de passe maître. L'OTP YubiKey est déjà actif dans Vaultwarden, mais il ne sert qu'à `bw login --method 3`, pas à `unlock`. Constats en lecture seule : la YubiKey testée a **0/3 emplacement OpenPGP rempli** et la clé de `pass` (`~/.password-store/.gpg-id`) est **logicielle**. `gpg --card-status` répondait `Card error` jusqu'à `gpgconf --kill scdaemon`.
- **31/10, KeePassXC** : fichier clé sorti de Dropbox (local 600), coffre en Argon2id 256 Mio avec phrase de passe, ouverture **PASS** avec les deux YubiKeys ; [runbook](runbooks/keepassxc.md), sonde `just keepassxc-readonly` **GO**. La secondaire liste 7 identifiants FIDO2 résidents (GitHub, Microsoft, AWS ×2, Bitwarden, Stripe, OpenAI) ; la liste résidente de la principale n'a pas été relevée, et un enregistrement non résident n'y apparaît pas : seule la liste du site fait foi. Rapport de santé du coffre : 148/176 mots de passe faibles, 108 réutilisés (jusqu'à 29 fois).

## Refactoring lecture seule — novembre 2026

- [x] **Inventaire des applets** : allowlist de commandes `ykman`, refus des sorties OTP contradictoires et compteurs FIDO2/PIV/OpenPGP incomplets (`*_UNREADABLE` plutôt que faux `GO`).
- [x] **KeePassXC** : parsing borné du seul en-tête externe KDBX, refus des champs malformés, des fichiers spéciaux et des algorithmes inconnus ; sélection locale du dernier fichier tolérante aux suppressions concurrentes.
- [x] **SSH FIDO2** : exécution de sondes limitée aux commandes autorisées, traitement unifié des timeouts/sorties, état `ForwardAgent` ambigu classé `UNKNOWN`.
- [x] **Justfile** : `just test` concis, `just test-verbose` pour investigations.
- [x] **Helpers partagés** : `probe_common.py` refuse les sorties OTP supplémentaires/contradictoires et les rôles libres ou ambigus ; limites d'exécution des commandes et contenu d'erreur Git stricts.
- [x] **Applets** : un état USB/NFC inconnu ou un compteur PIN/KDF répété ne peut plus produire un faux `GO`.
- [x] **SSH** : sortie d'erreur Git non vide et métadonnées d'agent manquantes/dupliquées deviennent `UNKNOWN` bloquant.
- [x] **KeePassXC** : détection des liens symboliques de fichier clé dans le cloud, `cloud_keyfile_scan` triétat, rejet des dossiers et des champs cryptographiques KDBX dupliqués.
- [x] **Prérequis système** : contrôles des binaires PostgreSQL regroupés dans `trusted_executable`, émission JSON partagée, sans commande d'administration.
- [x] **Contrats hermétiques** : scénarios de rejet ajoutés aux tests ; aucune exécution des tests ni diagnostic matériel demandée dans cette itération.
- [x] **Preuve d'exécution sur le HEAD** (01/11, `8dbc06f`, workstation, secondaire seule) : `just test` 96 OK ; `ssh-fido2`, `applets`, `keepassxc` **GO** ; `dependencies-readonly` **NO-GO** par conception (aucune preuve de restauration). Principale : mêmes sondes **GO** sur `1960a49`.
- [x] **Comparateur statique Compose** : `scripts/ops/compare-compose-contracts.py` (AST uniquement), champs `snapshot()` de `inspect-yubikey-dependencies-readonly.py`, état `SCHEMA_MATCH/NO-GO`, `runtime_parity_verified=false`, aucun appel Git/sonde ; recette `just compose-contract` et tests hermétiques ajoutés.
- [x] **Sortie JSON partagée** : les quatre sondes conservent leur `mode` lors d'une exception ; erreur expurgée, `status=NO-GO`, `blocking=[PROBE_EXCEPTION]` sans chemin privé ni traceback.
- [x] **Parité des valeurs simulées préparée** : `compare-probe-fixtures.py` compare les champs et les codes de sortie enregistrés sur scénarios synthétiques avec différences expurgées ; recette `just fixture-contract` (deux fichiers explicitement fournis).
- [x] **Comparaison hermétique Compose ↔ YubiKey préparée** : `test_compose_runtime_parity.py` couvre les valeurs de snapshots, `status=NO-GO`, code 0 du rapport JSON et refus des arguments code 2 ; `just parity-tests` exige un checkout Compose local. Aucune commande d'observation effective durant les scénarios mockés.
- [x] **Parité runtime du lot 1** (01/11, workstation) : `just compose-contract` **SCHEMA_MATCH**, `just parity-tests` OK, et les deux `inspect-yubikey-dependencies-readonly.py` (Compose et ici) lancés pour de vrai : **JSON identique**, codes 0 (sans argument) et 2 (argument refusé) identiques. Le wrapper Compose du lot 1 peut être déprécié ; les autres lots n'ont aucune parité prouvée.

## File de travail priorisée

| Priorité | Lot | Livrable | Gate / état |
| --- | --- | --- | --- |
| **P0 — maintenant** | 0 — déverrouillage Vaultwarden par YubiKey | Sous-clé de chiffrement OpenPGP sur la YubiKey principale **et** la YubiKey de secours (sauvegarde hors carte testée avant `keytocard`) ; mot de passe maître Vaultwarden dans `pass` chiffré pour cette clé ; déverrouillage depuis la Workstation `pass show … \| ssh truenas '… bw unlock --raw --passwordenv …'`, mot de passe jamais écrit sur disque ni tapé ; runbook + sonde lecture seule | **Décidé le 31/10, à faire maintenant** ; partie `pass` prête : [`bw-unlock`](runbooks/vaultwarden-unlock.md) (dotfiles), clé `pass` encore logicielle ; **procédure prête le 01/11** : [runbook sous-clé OpenPGP](runbooks/openpgp-sous-cle.md) (sauvegarde testée, secondaire sans `save`, principale avec) ; opération matérielle sur décision explicite de l'opérateur, après preuve de restauration sur la clé de secours ; **CODED 05/12** : diagnostic `just yubikey-pass-key-readonly` ; commentaires et lignes vides ignorés, plusieurs destinataires et talons GnuPG ambigus refusés, pas de démarrage automatique de l’agent. Réception Workstation **NOT_RUN** (lecture explicitement autorisée) : `ON_CARD_ONLY` indique une référence locale, pas la présence physique ni l’interchangeabilité des deux cartes |
| **P0 — maintenant** | 0b — paire de YubiKey interchangeables | Voir [liste « Paire de YubiKey »](#paire-de-yubikey-à-faire) ci-dessous | **En cours** : SSH GitHub tient avec la principale seule ; la perte de la secondaire coupe encore 6 identifiants FIDO2 (point 5) |
| P0 | 1 — prérequis offline | Collecteur de dépendances + fixtures + `just test` | **Fait** : PR #1 fusionnée ; `just test` 576 OK le 03/11 |
| P0 | 2 — lecture seule Workstation | Inventaire des commandes YubiKey actuellement exécutées depuis Compose ; tests host, GPG-agent, PC/SC, versions, état SSH-sk/FIDO2 **sans PIN ni données personnelles** | **Copié le 01/11** ([migration](migration.md#migration-complète-01112026)) ; sorties réelles identiques à Compose pour les sondes host/GPG/applications secondaire |
| P0 | 3 — récupération age/SOPS | Vérification des métadonnées de deux copies indépendantes (USB + cible hors support commun), test synthétique et restauration isolée | **Partiel** : une récupération SOPS avec identité USB a déjà été signalée PASS ; cela ne démontre pas deux copies indépendantes ni un PRA complet |
| P0 | 4 — escrow USB/NFS | Sonde client readonly + contrats de chemin NFS ; permissions strictes et cas d'échec NFS non monté | **NFS rejoué le 03/11** : copie serveur présente, copies chiffrées locale/NAS identiques, en-tête age v1 à un destinataire X25519, ACL NFS4 triviale sans lecture par un tiers, 7 copies candidates dans 96 snapshots ZFS (page 0) ; **restauration non testée** (déchiffrement sur décision de l'opérateur) ; USB d'escrow branchée le 03/11 : LUKS reconnu par son UUID mais verrouillé (`ESCROW_LUKS_LOCKED`), `yubikey-escrow-usb-identity-check` attend le déverrouillage par l'opérateur |
| P1 | 5 — protocole matériel | Inventaire FIDO2, OpenPGP, OTP2, PIV et 0x82 ; NO-GO par défaut | **Partiel** : SSH FIDO2 fait ([runbook](runbooks/ssh-fido2.md), sonde `ssh-fido2-readonly` + tests) ; inventaire FIDO2/OpenPGP/PIV/OTP en lecture seule fait ([runbook](runbooks/inventaire-applets.md), sonde `applets-readonly` : **GO**, conseils KDF/NFC/OTP non appliqués) ; **secondaire le 03/11** : PIV 0x82 `EMPTY_CONFIRMED`, PIV 9A seul occupé, OATH 2 comptes **sans mot de passe** ; **principale le 03/11** (`ykman --device`, les sondes du dépôt exigeant une seule clé branchée) : PIV 0x82 vide, 9A seul occupé, OATH 1 compte sans mot de passe, KDF OpenPGP désactivé, PIN FIDO2 minimum 4, YubiHSM Auth désactivé |
| P1 | 6 — compatibilité | Parité du `just --list`, chemins/imports, statuts/codes sortie 0/2 et wrappers Compose | **Fait (01/11)** : 87 recettes Compose sous les mêmes noms dans `compose.just`, 29 recettes `*-test` OK ; numéros de série via l'environnement |
| P1 | 7 — cutover GitOps | Marquer les anciens scripts Compose comme dépréciés, transférer les liens de runbook, puis supprimer seulement les doublons sans consommateurs | **Fait** : [nabla-compose#317](https://github.com/AlbanAndrieu/nabla-compose/pull/317) fusionnée le 01/11 |
| P2 | 8 — intégration dans Compose | Évaluer `security/nabla-yubikey` piné, sans submodule automatique ni données runtime | **Différé** jusqu'à release/commit testé |
| P2 | PT-01 — intégration pass-triage | Profil commun ([moteur principal](https://github.com/AlbanAndrieu/nabla-openclaw/blob/master/scripts/coder/devbox-pass-triage.py) ; [contrat d'extensions et déploiement](https://github.com/AlbanAndrieu/nabla-openclaw/pull/57)) ; extension uniquement pour règles et preuves offline spécifiques à YubiKey si nécessaire, sans aucun accès matériel ou secret implicite | **NOT_RUN** : parité `just test` et tests de refus, compte rendu commun au SHA exact, réception matérielle distincte par le propriétaire [décision factory SF-04/SF-05](https://github.com/AlbanAndrieu/nabla-openclaw/pull/58) : tâches code/docs et tests hermétiques sur OpenHands Community privé Talos/worker isolé ; aucune YubiKey, USB, clé GPG ou coffre dans le runner. Recette sur carte physique uniquement par opérateur autorisé sur Workstation, pas de résultat matériel inféré. |

## Paire de YubiKey (à faire)

Objectif : chacune des deux clés suffit seule. Les écritures matérielles restent lancées par l'opérateur, une clé branchée à la fois, en testant l'autre clé avant toute réécriture.

1. [x] **KeePassXC — principale** : `keepassxc-cli db-info … --yubikey "2:<série>"` avec elle seule : **PASS le 31/10** (slot 2 déjà programmé avec le même secret).
2. [x] **Copie NAS du coffre** (31/10) : remplacée par la version à la nouvelle phrase de passe (identique octet pour octet au coffre Dropbox), ouverte avec la principale : Argon2id 256 Mio, 176 entrées. La secondaire ouvre le même contenu (testée sur le coffre Dropbox).
3. [ ] **Fichier clé** : copie sur l'USB d'escrow chiffrée LUKS (`keepassxc-escrow/`, 700/600) **faite le 01/11**, identique aux copies locale et NAS. **Seconde copie hors ligne le 01/11** : archive `age -p` (phrase de passe hors du coffre) sur une clé USB non chiffrée, relue avec `age -d … | tar -tvf -` (13 entrées : identité age, fichier clé, coffre, certificats de révocation GPG, clés SSH, codes de récupération) ; à régénérer après chaque changement du coffre ou d'une clé. 

> CODED par la passe du 30/11 : retrait de la copie NAS, commande pour opérateur : `rm /mnt/nas/sauvegardes/keepassxc-escrow/usb-keyfile` (à lancer sur la workstation, RUNTIME).
Reste : attendre la décision du propriétaire pour supprimer la copie NAS rangée à côté du coffre.
4. [x] **SSH principale** (31/10) : `id_ed25519_sk_principale` créée, sur GitHub, acceptée avec la principale seule. `id_ed25519` reste sur GitHub en secours manuel mais n'est plus proposée à `github.com` (`Match host "*,!github.com"`), sinon elle authentifiait sans PIN quand la secondaire était absente ([runbook](runbooks/ssh-fido2.md)). Secours manuel `id_ed25519` attesté (commande du runbook). Fichiers `_sk` et `.pub` sauvegardés dans `lab/secret/ssh` (600/644), clés privées de cette sauvegarde passées en 600 ; la copie `id_ed25519` du NAS a la même empreinte que la clé courante. Test GitHub avec la **secondaire** seule **PASS** le 01/11 (`ssh -o ControlPath=none -T git@github.com`, `IdentitiesOnly yes`).
5. [ ] **FIDO2 principale** : vérifier dans la liste de chaque site que les deux YubiKey y sont, sinon enregistrer la manquante. **GitHub attesté le 01/11** : les deux sont des passkeys depuis mars 2024 (« You already registered this device » pour chacune). **Déclaré par l'opérateur le 04/11** : la principale est déjà sur Microsoft, Stripe, OpenAI, Cloudflare et Dashlane ; Vaultwarden la connaît seulement en Yubico OTP (slot 1), à passer en WebAuthn ([runbook](runbooks/vaultwarden-webauthn.md)). Reste AWS (×2). L'identifiant « Bitwarden » de la secondaire est ce Vaultwarden : il n'y a pas de compte bitwarden.com (précisé le 04/11). Adresse décidée le 04/11 : le nom public de `DOMAIN`, aussi en local pour les services TrueNAS et la workstation ; l'alias interne en HTTP ne porte pas WebAuthn ; vérifier aussi que la secondaire est sur Cloudflare et Dashlane. Sur GitHub, deux anciennes clés de 2FA (« Security keys », inutilisées depuis 02/2023) sont à identifier, puis à retirer si elles ne correspondent à aucune clé détenue.
6. [ ] **`id_ed25519` dans KeePassXC** (agent SSH), test truenas/pfsense coffre ouvert/verrouillé, puis retrait du fichier privé de `~/.ssh` (garder le `.pub`).
7. [ ] **Mots de passe** : rapport *Santé* de KeePassXC, rotation des réutilisés en commençant par les comptes de récupération (e-mail, GitHub, banque, Vaultwarden, registrar).
8. [ ] **Appui obligatoire** sur le slot 2 de la secondaire (`ykman otp chalresp --touch 2`, même secret) une fois l'étape 1 attestée.
9. [ ] **`YUBIKEY_ROLES`** déclaré localement le 31/10 (`~/.config/environment.d/50-yubikey-roles.conf`, la sonde affiche `principale`) ; décisions séparées sur OTP USB, NFC et KDF OpenPGP ([inventaire](runbooks/inventaire-applets.md)). **04/11, secondaire** : NFC restreint (PIV et OpenPGP coupés en NFC) et YubiHSM Auth désactivé, sonde **GO** ([configuration appliquée](runbooks/inventaire-applets.md#configuration-appliquée)) ; principale alignée le même jour (PIV et OpenPGP coupés en NFC). **OTP USB constaté le 31/10** : un effleurement a tapé un code Yubico OTP dans un terminal ; Vaultwarden utilisant Yubico OTP, ne pas désactiver sans le remplacer (ex. `ykman otp swap` pour un appui long, ou WebAuthn dans Vaultwarden). `ykman otp swap` déplacerait aussi le challenge-response KeePassXC du slot 2 vers le slot 1 : préférer WebAuthn, puis supprimer le slot 1 seul, sans couper l'interface OTP USB dont dépend le slot 2 ([runbook](runbooks/vaultwarden-webauthn.md)).
10. [ ] **OATH** : aucun compte commun entre les deux clés (principale 1, secondaire 2, comparaison des listes par nombre seulement le 03/11), et aucune n'a de mot de passe OATH. Enregistrer chaque secret TOTP sur les deux clés (ou documenter son secours), puis décider d'un mot de passe OATH.

## Séquence locale sans effet matériel

```bash
# Dans le dépôt dédié, branche PR #1 :
just test
just dependencies-readonly
just ssh-fido2-readonly
just applets-readonly

# Dans nabla-compose actualisé, comparer l'inventaire
# sans déplacer ou nettoyer de fichiers :
python3 scripts/ops/plan-repository-split.py
python3 -m unittest discover -s tests -p 'test_repository_split_plan.py' -v
git grep -n -E 'yubikey-|age-escrow|sops' -- justfile scripts tests docs
```

**GO pour le transfert d'un lot :** provenance/licence revues, scripts et tests migrés ensemble, aucun secret/dump/identifiant matériel, sorties et codes identiques, vérifications offline PASS, anciens points d'entrée maintenus. **NO-GO matériel :** pas de changement PIN/PUK/OTP2, PIV9A/PIV82/F9, GPG, SSH authorized_keys, PAM ou provisioning sans décision séparée et preuves de restauration indépendantes.

**DONE extraction :** `nabla-yubikey` détient les commandes client et les runbooks opérationnels ; `nabla-compose` garde exclusivement les interfaces serveur/stockage et wrappers transitoires explicites, puis retire les doublons après revue ; aucun secret dans Git et PRA de récupération attesté sur copies indépendantes.

Références : [plan de migration](migration.md) ; [ADR de séparation Compose](https://github.com/AlbanAndrieu/nabla-compose/blob/master/docs/adr/adr-repository-split-workstation-yubikey-20261030.md).

## CRYPTO-01 / H13 — signatures et transport
- Diagnostic SSH-FIDO2 : offre hybride locale distincte de signature PQC et négociation ; les clés FIDO2 Ed25519/ECDSA restent classiques. Inventaire public local chez [Workstation](https://github.com/AlbanAndrieu/ansible-workstation/pull/57) ; inventorier GitHub keys/CA, OpenPGP, PIV, age/SOPS par métadonnées non secrètes et usage dans le CBOM privé [H13](https://github.com/AlbanAndrieu/nabla-compose/pull/542).
- Préparer migration hybride ML-DSA après compatibilité firmware/client/serveur, conserver deux clés de secours et contrôle humain ; aucune mutation/révocation de carte ni restauration sans recette opérateur. Runtime NOT_RUN.

## H13 / SAST-01 — sûreté du code client (08/12)

P1 : appliquer le [contrat commun SARIF / pilote Compose #559](https://github.com/AlbanAndrieu/nabla-compose/pull/559) exclusivement aux scripts et fixtures synthétiques du clone isolé. Aucun accès à une carte, clé, PIN/PUK, GPG, NFS, identités age, coffre ou secrets, aucune modification matérielle. Garder `just test` et les preuves offline; toute remédiation doit fournir un test négatif et rescan, Draft uniquement. L2/L3, scanner réel/import et matériel NOT_RUN.

Cible « Renovate du code source » : [OASIS SARIF 2.1.0 Errata 01](https://docs.oasis-open.org/sarif/sarif/v2.1.0/sarif-v2.1.0.html) et [schéma officiel épinglé](https://github.com/oasis-tcs/sarif-spec/blob/1742a253eb654bf8a4ed7c60eaef7412b2c23553/sarif-2.1/schema/sarif-schema-2.1.0.json) privilégiés pour rapports SAST, baselines et fixes. P1 : `validate`/`baseline` du CLI central uniquement sur scripts et fixtures synthétiques, `absent` ≠ résolu. Fixes SARIF de règle puis IA locale autorisée, correctif limité aux fichiers suivis et lié au SHA, tests négatifs indépendants et rescan; Draft, aucun merge automatique. Ne lire ni carte, ni HOME, ni matériel, ni clés; aucune correction matérielle. Runtime NOT_RUN.
