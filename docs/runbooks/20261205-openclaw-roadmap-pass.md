| item | classe | blocage | question ou commande de réception |
|------|--------|---------|----------------------------------|
3 — récupération age/SOPS | RUNTIME | restauration non testée, USB escrow LUKS verrouillée | Déverrouiller l'USB LUKS sur la Workstation puis valider la restauration PRA
5 — protocole matériel | RUNTIME | PIV82 non provisionné, NO-GO matériel maintenu | Superviser sur Workstation l'inventaire PIV (aucune écriture)
10 — OATH | RUNTIME | aucun secret TOTP commun aux deux clés | Inscrire les TOTP sur les deux YubiKey et décider du mot de passe OATH

CI master | NOT_RUN | aucun workflow dans le dépôt (`.github/workflows` absent), `gh run list --commit fcfd78b` vide, statut combiné pending | Mainteneur : confirmer si une CI est attendue ; sinon la porte locale `just test` fait foi
| 0 | RUNTIME | diagnostic `just yubikey-pass-key-readonly` CODED le 05/12 ; reste la sous-clé OpenPGP sur les deux cartes (`keytocard`), opération matérielle de l'opérateur | runbook [sous-clé OpenPGP](openpgp-sous-cle.md), après preuve de restauration sur la clé de secours |
| 0b | RUNTIME | étapes 3, 5 à 10 de la liste « Paire de YubiKey » : enregistrements FIDO2, OATH, slot 2 à appui, rotation de mots de passe, toutes sur carte physique | opérateur, une clé branchée à la fois |
| 3 | RUNTIME | seconde copie indépendante et restauration isolée age/SOPS non prouvées | restauration isolée par l'opérateur |
| 4 | DÉCISION | restauration de l'escrow USB/NFS non testée : déchiffrement sur décision de l'opérateur ; USB LUKS verrouillée | `yubikey-escrow-usb-identity-check` après déverrouillage par l'opérateur |
| 5 | DÉCISION | inventaire fait ; conseils KDF OpenPGP, NFC et OTP non appliqués | choix du propriétaire, puis sonde `applets-readonly` |
| 8 | DÉCISION | intégration dans Compose différée jusqu'à une release testée | décision du propriétaire |
| Maintenir un seul owner pour les diagnostics OTP2, | RUNTIME | part code faite : `tests/test_single_diagnostic_owner.py` (aucune CLI matérielle hors `scripts/workstation/`, recettes limitées à ce dossier, `check` sans écriture) ; reste la recette matérielle OTP2 | opérateur sur Workstation : `just yubikey-otp2-secondary-readonly` après approbation des lectures matériel |
| Contrat inter-dépôts pour PAM / dépendances YubiKe | DÉCISION | part code faite : `tests/test_pam_contract.py` ; reste l'acceptation du contrat par le propriétaire et l'audit PAM non mutant côté `ansible-workstation` | propriétaire : accepter le contrat ; Workstation : audit PAM Ansible en lecture seule |
| Harmoniser les commandes de préflight YubiKey dans | RUNTIME | Part code faite hors ligne ; exécution sur la workstation non observée | `bash scripts/workstation/diagnose-gpg-smartcard.sh --readonly` sur la workstation vérifiée, après accord du propriétaire pour les lectures hôte |
| Proposer à Ansible la liste minimale de prérequis | DÉCISION | part code faite : `scripts/workstation/propose-os-prerequisites.py` et `tests/test_os_prerequisites_proposal.py` ; reste l'adoption côté `ansible-workstation` et le choix des versions épinglées | propriétaire : accepter la matrice ; Workstation : `just os-prerequisites-proposal` après accord pour les lectures hôte |
