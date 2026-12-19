| item | classe | blocage | question ou commande de réception |
|------|--------|---------|-----------------------------------|
| 0 — déverrouillage Vaultwarden par YubiKey | RUNTIME | blocage | .gpg-id introuvable (preuve par outil impossible, code non publiable ce run) |
| 0b — paire de YubiKey interchangeables | RUNTIME | blocage | réception (suppression effectif de la copie NAS du coffre et vérification opérateur requise) |
| 3 — récupération age/SOPS | RUNTIME | blocage | réception (vérification opérateur de deux copies indépendantes USB + cible hors support commun, aucune validation automatique possible sans accès physique) |
| 4 — escrow USB/NFS | RUNTIME | blocage | réception (preuve physique NFS et USB/escrow non testable sans support opérationnel ni clé) |
| 5 — protocole matériel | RUNTIME | blocage | réception (preuve physique par operator pour FIDO2/OpenPGP/OTP2/PIV ; aucun test matériel ici sans YubiKey) |
| 8 — intégration dans Compose | DÉCISION | Comparateur statique testé hors ligne ; ajout du consommateur Compose non approuvé, aucun submodule ajouté | Propriétaire : choisir un SHA testé et approuver le consommateur security/nabla-yubikey dans une PR Compose séparée ; voir 20261219-openclaw-roadmap-pass.md |
