# Nabla YubiKey

**Statut : migration copiée le 01/11/2026** (scripts, tests, docs et 87 recettes `yubikey-*` de Compose dans [`compose.just`](compose.just)) ; cutover Compose par PR séparée.

Les numéros de série ne sont jamais dans ce dépôt : les scripts ciblant une clé précise lisent
`YUBIKEY_PRIMARY_SERIAL` et `YUBIKEY_BACKUP_SERIAL` dans l'environnement privé
(`~/.config/environment.d/`). Sans eux, ils retombent sur des valeurs factices et refusent la clé
branchée. `just test` retire ces variables pour rester hermétique.

Dépôt dédié aux **contrôles, tests hermétiques et procédures de
restauration YubiKey/age/SOPS/SSH-FIDO2**. Il succède progressivement
aux 84 recettes `yubikey-*` de
[Compose PR #295](https://github.com/AlbanAndrieu/nabla-compose/pull/295) (désormais fusionnée).

## Périmètre

- YubiKey 5 NFC : FIDO2/WebAuthn, SSH-sk, OpenPGP, PIV et OTP.
- Disarm du kill switch panique du homelab : signature FIDO2 des clés SSH-sk existantes (PIN +
  toucher), une des deux clés suffit, clés publiques seules côté poste. L'OTP slot 2, celui de
  KeePassXC, n'est pas utilisé : voir
  [Kill switch homelab](docs/workstation-yubikey-full-capabilities.md#kill-switch-homelab-disarm-par-yubikey).
- Diagnostics read-only et fixtures hors matériel.
- Escrow age/SOPS : vérification des copies indépendantes, restauration
  isolée, métadonnées NFS.
- Préparation de sauvegardes et runbooks avec critères GO/NO-GO.

**Interdictions sans consentement spécifique :** effacer/provisionner
une YubiKey, modifier PIN/PUK/OTP/PIV, éditer PAM/authorized_keys,
déchiffrer ou transférer des clés de récupération. Les commandes
modificatrices doivent rester explicites, interactives et séparées
des checks.

Le dépôt est **public**. Ne jamais y committer des identités
`age`, archives `.age` privées, états smartcard, secrets, fichiers
`secrets.env.sops`, extraits d'historique ou copies de
`~/.gnupg`. Réviser les fichiers avant tout transfert.

## Responsabilités

- `ansible-workstation` : seulement les prérequis **OS** optionnels
  (`pcscd`, `libfido2`, `ykman`, `opensc`), jamais PAM ou
  les applets YubiKey.
- `nabla-compose` : dataset TrueNAS, exports NFS, ACL et intégrations ; le kill switch
  panique du homelab (script, configuration, enrôlement des clés).
- Ce dépôt : opérations matérielles explicites, vérifications client
  et méthodes de reprise testées.

La migration se fait par **copies de fichiers sélectionnés +
tests/fixturés**, jamais par réécriture aveugle de l'historique Git.

Voir [roadmap priorisée](docs/roadmap.md), [plan de migration](docs/migration.md) et
[runbook SSH FIDO2](docs/runbooks/ssh-fido2.md) et
[inventaire des applets](docs/runbooks/inventaire-applets.md),
[coffre KeePassXC](docs/runbooks/keepassxc.md),
[sous-clé OpenPGP de `pass`](docs/runbooks/openpgp-sous-cle.md),
[WebAuthn dans Vaultwarden](docs/runbooks/vaultwarden-webauthn.md). Le submodule dans
`nabla-compose` sera étudié après une première release locale testée.

## Roadmap de certificats PIV et HashiCorp Vault

Voir [Vault PKI + YubiKey : architecture, inventaire P0, émission, révocation et récupération](docs/roadmap-vault-pki.md). **Projet documentaire uniquement** : aucun provisionnement automatique, aucune modification matérielle sans autorisation explicite.
