| item | classe | blocage | question ou commande de réception |
|------|--------|---------|----------------------------------|
3 — récupération age/SOPS | RUNTIME | restauration non testée, USB escrow LUKS verrouillée | Déverrouiller l'USB LUKS sur la Workstation puis valider la restauration PRA
5 — protocole matériel | RUNTIME | PIV82 non provisionné, NO-GO matériel maintenu | Superviser sur Workstation l'inventaire PIV (aucune écriture)
10 — OATH | RUNTIME | aucun secret TOTP commun aux deux clés | Inscrire les TOTP sur les deux YubiKey et décider du mot de passe OATH

CI master | NOT_RUN | aucun workflow dans le dépôt (`.github/workflows` absent), `gh run list --commit fcfd78b` vide, statut combiné pending | Mainteneur : confirmer si une CI est attendue ; sinon la porte locale `just test` fait foi
