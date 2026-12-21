> Réconciliation mise à jour le 2026-12-21 (base master `01688e4`, PR #26 fusionnée) : P0–P4 disposent déjà de code hors ligne ; cette passe corrige le refus des déclarations P1 ambiguës (8 tests PASS). ADR PROPOSED, laboratoire et matériel NOT_RUN ; voir les [réceptions Workstation](roadmap-recettage.md) et la [trace](runbooks/20261220-openclaw-roadmap-pass.md). SAN/EKU, CRL/CDP et attestation ne sont pas prouvés par les tests de déclaration.

# Roadmap — certificats YubiKey PIV avec HashiCorp Vault PKI

Statut : **proposition, non déployée** (2026-11-02). Aucun certificat, slot, PIN/PUK ou secret n'est modifié par cette documentation.

## Architecture cible

```mermaid
flowchart TD
  R["Root CA hors ligne (clé protégée)"] -->|signe la CA intermédiaire| V["Vault PKI — Issuing CA"]
  Y["YubiKey primaire / secondaire — PIV 9A"] -->|génère la clé privée localement| C["CSR — clé publique uniquement"]
  C -->|demande contrôlée| V
  V -->|certificat X.509 signé| Y
  V -->|CRL et informations CA| T["Clients / validateurs de certificats"]
  V -->|événements d'émission et révocation| A["Audit / alertes"]
```

**Frontière de sécurité :** la clé privée PIV reste dans la YubiKey ; Vault signe une CSR et ne reçoit jamais la clé privée. Deux YubiKey = deux clés privées indépendantes et deux certificats distincts. Le certificat professionnel doit rester sous la gouvernance de la PKI d'entreprise ; ne jamais importer une CA personnelle dans Entra ID sans validation IAM.

## Priorités et critères de fin

| Priorité | Travail | Validation / Done |
| --- | --- | --- |
| P0 | Inventaire **read-only** des slots PIV 9A/9C/9D/9E et 82–95, des certificats présents, issuer, SAN/EKU, serial, validité, CRL/CDP et attestation ; aucune donnée sensible committée | Rapport anonymisé par clé, distinction `certificat présent` / `clé possible` / `inconnu`, tests hermétiques ; **20/12 : 6 tests PASS hors ligne** ; [fiche de réception](recettes/pki-p0-inventaire.md), matériel NOT_RUN. SAN/EKU, CRL/CDP et attestation restent hors couverture de la sonde expurgée |
| P1 | ADR de confiance PKI : Root CA hors ligne, CA intermédiaire Vault, politiques de noms/EKU, rôles de signature, TTL, endpoints CA/CRL, sauvegarde/reprise, ACL et audit | **CODED / TESTED 21/12** : refus des doublons JSON et EKU structurés (8 tests hors ligne PASS, rouge puis vert). ADR PROPOSED ; CA/CRL en labo **NOT_RUN**, [fiche de réception](recettes/pki-p1-confiance.md). Aucun déploiement de confiance implicite |
| P2 | Prototype `ykman`/PKCS#11 : clé générée **sur la clé** ; CSR ; `pki/sign/<role>` ; import du seul certificat public, avec confirmation explicite | **TESTED 21/12** : vérificateur public CSR/certificat/CA, 7 tests OpenSSL jetables PASS. Génération sur carte, signature Vault, import et non-exportabilité **NOT_RUN**, [fiche de réception](recettes/pki-p2-chaine.md) ; approbations matérielles séparées |
| P3 | Automatisation d'alertes J-60/J-30/J-7, renouvellement contrôlé, révocation et publication CRL ; inventaire sans identifiants personnels publics | **CODED / TESTED 21/12** : erreurs OpenSSL distinctes de l’expiration, révocation établie par diagnostic exact (7 tests PASS, rouge puis vert). Renouvellement, publication CRL et audit réels **NOT_RUN**, [fiche de réception](recettes/pki-p3-cycle.md) |
| P4 | Runbooks de reprise : perte de la clé, remplacement, backup de la CA, indisponibilité Vault et restauration des données chiffrées ; publication de la vue architecturale dans `nabla-site-alban` | **CODED / TESTED 21/12** : statuts d’exercice ambigus refusés (7 tests PASS, rouge puis vert). Exercices réels et vue site **NOT_RUN**, [fiche de réception](recettes/pki-p4-reprise.md). Aucune clé privée dans Git, logs ou Vault PKI |

## Décisions et garde-fous

- Le slot **9A** est réservé à l'authentification ; **9C** à la signature ; **9D** à la gestion de clé/chiffrement ; **9E** à l'authentification carte. Les slots 82–95 sont « retired key management » : ne pas les présenter comme des slots d'identité Entra CBA interchangeables.
- Ne pas déduire qu'un slot contient une clé de la seule absence de certificat X.509.
- Vérifier les limitations algorithmiques, la prise en charge des PIN/PUK, le middleware et les règles d'association avant tout essai Entra CBA.
- Ne pas écraser le certificat 9A existant, l'attestation F9 ni la clé de gestion PIV ; toutes les écritures nécessitent une approbation explicite par action.
- Vault PKI n'est pas le gestionnaire matériel PIV : `ykman` ou PKCS#11 assure l'interface locale.
- Pour **9D**, une clé privée non exportable perdue peut rendre des données indéchiffrables : établir une politique de récupération avant d'utiliser ce slot.
- Les URL CRL doivent être atteignables par les validateurs cibles ; tester révocation, cache et indisponibilité.
- Les backups de la CA (et procédures unseal/restore Vault) doivent être chiffrés, séparés et vérifiés ; ne jamais publier les secrets ni l'inventaire nominatif dans ce dépôt public.

## Sources

- [Vault PKI](https://developer.hashicorp.com/vault/docs/secrets/pki)
- [Yubico — slots PIV](https://developers.yubico.com/PIV/Introduction/Certificate_slots.html)
- [Microsoft — Entra CBA](https://learn.microsoft.com/en-us/entra/identity/authentication/how-to-certificate-based-authentication)
