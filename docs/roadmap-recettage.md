# Réceptions Workstation — nabla-yubikey

[Roadmap principale](roadmap.md) · [Trace de passe](runbooks/20261229-openclaw-roadmap-pass.md)

Réceptions ouvertes, toutes **NOT_RUN**. Les fiches préparent le travail
sur Workstation : elles n'autorisent ni accès matériel automatique ni mutation.
Le reçu doit viser le SHA exact testé, avec statuts expurgés uniquement.
Commencer par les P0 ; une preuve historique ne vaut pas réception courante.

| Priorité | Item / fiche | Responsable | État |
| --- | --- | --- | --- |
| P0 | [Contrat inter-dépôts pour PAM / dépendances YubiKe](recettes/contrat-pam.md) (`docs/recettes/contrat-pam.md`) | Mainteneur ansible-workstation et propriétaire | NOT_RUN |
| P0 | [0 — déverrouillage Vaultwarden par YubiKey](recettes/lot-0-vaultwarden.md) (`docs/recettes/lot-0-vaultwarden.md`) | Propriétaire sur Workstation | NOT_RUN |
| P0 | [0b — paire de YubiKey interchangeables](recettes/lot-0b-interchangeabilite.md) (`docs/recettes/lot-0b-interchangeabilite.md`) | Propriétaire sur Workstation | NOT_RUN |
| P0 | [3 — récupération age/SOPS](recettes/lot-3-recuperation-age-sops.md) (`docs/recettes/lot-3-recuperation-age-sops.md`) | Propriétaire sur Workstation | NOT_RUN |
| P0 | [4 — escrow USB/NFS](recettes/lot-4-escrow-usb-nfs.md) (`docs/recettes/lot-4-escrow-usb-nfs.md`) | Propriétaire sur Workstation et mainteneur Compose pour le serveur | NOT_RUN |
| P0 | [Maintenir un seul owner pour les diagnostics OTP2,](recettes/responsable-diagnostics.md) (`docs/recettes/responsable-diagnostics.md`) | Mainteneur ansible-workstation | NOT_RUN |
| P1 | [5 — protocole matériel](recettes/lot-5-protocole-materiel.md) (`docs/recettes/lot-5-protocole-materiel.md`) | Propriétaire sur Workstation | NOT_RUN |
| P1 | [Harmoniser les commandes de préflight YubiKey dans](recettes/preflight-gpg.md) (`docs/recettes/preflight-gpg.md`) | Propriétaire sur Workstation | NOT_RUN |
| P2 | [8 — intégration dans Compose](recettes/lot-8-contrat-compose.md) (`docs/recettes/lot-8-contrat-compose.md`) | Mainteneur Compose | NOT_RUN |
| P1 | [Sauvegarde indépendante](recettes/sauvegarde-independante.md) (`docs/recettes/sauvegarde-independante.md`) | Propriétaire et mainteneur Ansible | NOT_RUN |
| P2 | [Catalogue de conformité](recettes/catalogue-conformite.md) (`docs/recettes/catalogue-conformite.md`) | Propriétaire et mainteneur catalogue | NOT_RUN |
| P0 | [Inventaire PIV PKI](recettes/pki-p0-inventaire.md) (`docs/recettes/pki-p0-inventaire.md`) | Propriétaire | NOT_RUN |
| P1 | [Confiance PKI](recettes/pki-p1-confiance.md) (`docs/recettes/pki-p1-confiance.md`) | Propriétaire et mainteneur PKI | NOT_RUN |
| P2 | [Chaîne CSR / certificat](recettes/pki-p2-chaine.md) (`docs/recettes/pki-p2-chaine.md`) | Propriétaire et mainteneur PKI | NOT_RUN |
| P3 | [Cycle de vie PKI](recettes/pki-p3-cycle-vie.md) (`docs/recettes/pki-p3-cycle-vie.md`) | Propriétaire et mainteneur PKI | NOT_RUN |
| P4 | [Reprise PKI](recettes/pki-p4-reprise.md) (`docs/recettes/pki-p4-reprise.md`) | Propriétaire et mainteneur PKI | NOT_RUN |
| P0 | [Comparaison GPG de la paire](recettes/gpg-comparaison-paire.md) (`docs/recettes/gpg-comparaison-paire.md`) | Propriétaire | NOT_RUN |

| P0 | [Journaux hôte GPG/PCSC](recettes/gpg-journaux-hote.md) (`docs/recettes/gpg-journaux-hote.md`) | Propriétaire sur Workstation | NOT_RUN |

| P0 | [Transports GPG isolés](recettes/gpg-transports-isoles.md) (`docs/recettes/gpg-transports-isoles.md`) | Propriétaire sur Workstation | NOT_RUN |

| P0 | [Retour arrière GPG](recettes/gpg-rollback-local.md) (`docs/recettes/gpg-rollback-local.md`) | Propriétaire sur Workstation | NOT_RUN |

| P0 | [Sous-clés et destinataires GPG](recettes/gpg-identites-destinataires.md) (`docs/recettes/gpg-identites-destinataires.md`) | Propriétaire et mainteneur sauvegardes | NOT_RUN |

| P1 | [Prérequis OS proposés](recettes/prerequis-os.md) (`docs/recettes/prerequis-os.md`) | Mainteneur ansible-workstation | NOT_RUN |

| P0 | [Sauvegarde GPG privée](recettes/gpg-sauvegarde-privee.md) (`docs/recettes/gpg-sauvegarde-privee.md`) | Propriétaire et mainteneur sauvegardes | NOT_RUN |

| P0 | [Signature et restauration privée](recettes/gpg-signature-restauration.md) (`docs/recettes/gpg-signature-restauration.md`) | Propriétaire et mainteneur sauvegardes | NOT_RUN |

| P0 | [Identités GPG de secours](recettes/gpg-identites-secours.md) (`docs/recettes/gpg-identites-secours.md`) | Propriétaire et mainteneur sauvegardes | NOT_RUN |

| P1 | [Consommateurs CA historique](recettes/pki-consommateurs-historiques.md) (`docs/recettes/pki-consommateurs-historiques.md`) | Propriétaire et mainteneurs PKI/applications | NOT_RUN |

| P1 | [Correspondance CA historique](recettes/pki-ca-historique.md) (`docs/recettes/pki-ca-historique.md`) | Propriétaire et mainteneur PKI | NOT_RUN |

| P1 | [Racine hors ligne](recettes/pki-racine-hors-ligne.md) (`docs/recettes/pki-racine-hors-ligne.md`) | Propriétaire et mainteneur PKI | NOT_RUN |

| P1 | [Sauvegarde et signature PKI](recettes/pki-sauvegarde-signature.md) (`docs/recettes/pki-sauvegarde-signature.md`) | Propriétaire et mainteneur PKI/sauvegardes | NOT_RUN |

| P1 | [Intermédiaire isolée](recettes/pki-intermediaire-isolee.md) (`docs/recettes/pki-intermediaire-isolee.md`) | Mainteneurs PKI/Compose et propriétaire | NOT_RUN |

| P2 | [Identités SSH et secours](recettes/ssh-identites-secours.md) (`docs/recettes/ssh-identites-secours.md`) | Propriétaire sur Workstation et mainteneur de chaque cible | NOT_RUN |

| P2 | [PAM U2F avec deux clés](recettes/pam-deux-cles.md) (`docs/recettes/pam-deux-cles.md`) | Mainteneur ansible-workstation et propriétaire | NOT_RUN |

| P2 | [age multi-destinataires](recettes/age-destinataires-multiples.md) (`docs/recettes/age-destinataires-multiples.md`) | Propriétaire sur Workstation | NOT_RUN |

| P2 | [GNOME Keyring indépendant](recettes/gnome-keyring-independant.md) (`docs/recettes/gnome-keyring-independant.md`) | Propriétaire et mainteneur ansible-workstation | NOT_RUN |

| P2 | [PIV82 première identité](recettes/piv82-premiere-identite.md) (`docs/recettes/piv82-premiere-identite.md`) | Propriétaire sur Workstation | NOT_RUN |

## Décisions séparées

PIN/contact, restauration isolée, authentification et lectures hôte exigent
les accords décrits par chaque fiche. Une inscription, suppression, rotation,
modification PAM ou écriture PIV/OpenPGP n'est jamais autorisée par cet index.
Choix du consommateur Compose et adoption OS : mainteneurs concernés et
propriétaire, selon les tableaux du runbook. Aucun secret ni matériel exporté.
