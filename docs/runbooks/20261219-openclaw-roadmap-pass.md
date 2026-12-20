# Passe du 19/12/2026 — contrat Compose

## Pourquoi et résultat

Lot 8, P2, `docs/roadmap.md` : évaluer une intégration épinglée à un commit
immuable, sans ajout automatique de submodule ni données runtime. Le
comparateur de contrat existant inspecte l'arbre syntaxique Python (AST),
sans importer ni exécuter le code examiné. Un retour de fonction interne
était pris à tort pour le dictionnaire de `snapshot()` : résultat
`SCHEMA_MATCH` alors que `snapshot()` ne renvoyait rien.

Le comparateur exige désormais un unique retour final direct. Un retour
conditionnel sans solution de repli est également refusé. C'est une
validation conservative de forme, pas une preuve d'exécution du code.

- Avant : 5 tests existants PASS ; nouveau test de retour imbriqué FAIL
  (`SCHEMA_MATCH` au lieu de `NO-GO`).
- Après : `AGENT_EXECUTION_MODE=offline python3 -m unittest discover -s tests
  -p 'test_compose_contract_parity.py' -v` : 7 tests PASS.
- `runtime_parity_verified=false` et `hardware_mutation_authorized=false`
  restent inchangés ; aucune dépendance ajoutée.
- La porte complète est exécutée par `pass-triage check` au commit exact.

## Consolidation

La ligne du lot 8 et la réconciliation de la roadmap distinguent désormais
le code vérifié et la décision externe. Les preuves de lots déjà fusionnés
ne sont pas comptées comme livraisons de cette passe. Les anciennes pages
`docs/migration.md` et `docs/migrations/` restent des traces datées de
l'extraction : la roadmap courante est la référence de statut. Aucun nouveau
mécanisme de checkout n'est nécessaire avant la décision du propriétaire.
Priorité suivante : décider du consommateur et du SHA, puis réceptionner
le contrat dans la PR Compose correspondante, sans mise à jour automatique.

## Dépendances précises

| item | classe | blocage | question ou commande de réception |
| --- | --- | --- | --- |
| 8 — intégration dans Compose | DÉCISION | Aucun SHA d'intégration ni consommateur Compose approuvé ; le test synthétique ne prouve pas un déploiement | Propriétaire : approuver ou refuser un consommateur `security/nabla-yubikey` épinglé au SHA testé, dans une PR Compose séparée ; mainteneur Compose : implémenter seulement après cette décision |
| 8 — intégration dans Compose | RUNTIME | `just compose-contract` et `just parity-tests` NOT_RUN contre Compose : checkout source compatible absent, copies historiques retirées depuis Compose #317 | Après décision, mainteneur Compose : choisir une source de référence de confiance, puis sur Workstation `COMPOSE_ROOT=/chemin/checkout-reference just compose-contract` et `COMPOSE_ROOT=/chemin/checkout-reference just parity-tests` ; ne pas confondre ces tests simulés avec la recette matérielle |

Matériel, NFS, secrets et déploiement : NOT_RUN, hors périmètre de la devbox.
Pas d'optimisation de performance : aucun besoin mesuré ; la robustesse du
contrat est l'amélioration cohérente de cette passe.

## Lot 0 — preuve de code existant et réception séparée

Le moteur a ensuite sélectionné le lot 0 (P0) : permettre le déverrouillage
Vaultwarden via `pass`, qui chiffre les mots de passe avec OpenPGP, avec
chacune des deux YubiKey séparément. Le diagnostic existant a été relu et
ses 11 tests hermétiques rejoués PASS (`test_pass_gpg_key_readonly.py`).
Aucun appel GnuPG réel : les appels sont simulés. Le code refuse les
identifiants ambigus, distingue talon et référence carte, ne prouve ni
présence physique ni restauration. Aucun nouveau correctif nécessaire
observé dans ce périmètre.

| item | classe | blocage | question ou commande de réception |
| --- | --- | --- | --- |
| 0 — déverrouillage Vaultwarden par YubiKey | RUNTIME | Réception NOT_RUN : aucune carte, aucun coffre ni accès GnuPG autorisé sur la devbox ; l'absence de `.gpg-id` n'a pas été recherchée et n'est pas une panne | Propriétaire sur Workstation après accord de lecture : `just yubikey-pass-key-readonly` ; puis preuves de sauvegarde restaurable et de fonctionnement de chaque carte seule selon `openpgp-sous-cle.md`, sans écriture matérielle implicite |

## Lot 0b — interchangeabilité

Le code existant de préparation des cinq volets de sauvegarde a été relu
et `AGENT_EXECUTION_MODE=offline just yubikey-backup-five-test` rejoué :
10 tests PASS. Les scénarios refusent le matériel si un prérequis hôte
échoue, exigent une activation explicite et restent `NO-GO` / `NOT_VERIFIED`.
Ils ne constituent pas une preuve que les deux clés fonctionnent.

| item | classe | blocage | question ou commande de réception |
| --- | --- | --- | --- |
| 0b — paire de YubiKey interchangeables | RUNTIME | NOT_RUN : les inscriptions FIDO2 par site, les coffres et les deux cartes sont inaccessibles ici ; aucune authentification réelle ni copie d'escrow vérifiée | Propriétaire : contrôler la liste des deux clés sur chaque site puis tester chacune seule selon `vaultwarden-webauthn.md` et `ssh-fido2.md` ; garder le secours existant avant toute suppression |
| 0b — paire de YubiKey interchangeables | DÉCISION | La suppression du fichier clé NAS, l'appui OTP et les changements OATH exigent chacun une décision explicite, pas un automatisme de roadmap | Propriétaire : arbitrer les points 3, 8 et 10 de la section « Paire de YubiKey » dans `docs/roadmap.md` après preuve de secours indépendant |

## Lot 3 — récupération age/SOPS

Le validateur existant d'attestation indépendante acceptait deux champs
JSON de même nom : un `true` final effaçait un `false` précédent. Le nouveau
test a échoué avant correction (code 0 au lieu de 1). Le parseur refuse
désormais tout doublon, avec erreur expurgée. Après correction : 9 tests
PASS dans `test_recovery_backup_attestation.py`. Une attestation reste une
déclaration humaine, jamais une preuve de restauration physique.

| item | classe | blocage | question ou commande de réception |
| --- | --- | --- | --- |
| 3 — récupération age/SOPS | RUNTIME | Copies indépendantes USB/hors NAS et restauration réelle NOT_RUN : supports et secrets hors périmètre de la devbox | Propriétaire : prouver une restauration isolée depuis chaque support indépendant, puis fournir uniquement l'attestation expurgée booléens/date à `just recovery-backup-attestation <fichier.json>` selon `pki-recovery-vault-yubikey.md` ; ne publier aucun secret |

## Lot 4 — escrow USB/NFS

Contrats existants relus et rejoués hors ligne :
`test_usb_identity_backup_nfs4_acl.py` (11 tests) et
`test_yubikey_escrow_nfs_copy.py` (12 tests) PASS. Les fixtures simulent les
permissions, l'absence/mauvaise cible NFS, le refus d'écrasement et les courses
de publication. Aucun serveur NFS, SSH ou fichier chiffré réel consulté ;
aucune copie persistante effectuée, seulement des fichiers synthétiques
jetables. Aucun défaut supplémentaire reproduit dans ces contrôles.

| item | classe | blocage | question ou commande de réception |
| --- | --- | --- | --- |
| 4 — escrow USB/NFS | RUNTIME | NOT_RUN : USB réelle, montage NFS, permissions effectives et restauration indisponibles ici ; les constats de novembre sont historiques | Propriétaire sur Workstation après accord de lecture : `just yubikey-escrow-usb-status`, puis `just yubikey-escrow-usb-identity-check` si support accessible ; contrôle du serveur avec le mainteneur Compose et restauration isolée séparée, aucune écriture implicite |

## Lot 5 — reprise du 20 décembre

Code corrigé et preuves hors ligne dans le [runbook du 20/12](20261220-openclaw-roadmap-pass.md).

| item | classe | blocage | question ou commande de réception |
| --- | --- | --- | --- |
| 5 — protocole matériel | RUNTIME | NOT_RUN : absence de cartes et de lecture matérielle autorisée sur la devbox ; les tests synthétiques ne prouvent pas leur état réel | Propriétaire sur Workstation après accord de lecture : `just applets-readonly`, une clé branchée à la fois ; réception PIV 0x82 distincte selon le runbook du 20/12, aucune mutation implicite |
