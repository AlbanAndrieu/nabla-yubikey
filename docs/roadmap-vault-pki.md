> Réconciliation mise à jour le 2026-12-21 (base master `01688e4`) : P1 renforcé : doublons JSON et EKU structurés refusés, 8 tests hors ligne PASS ; [réception P1](recettes/pki-p1-confiance.md) NOT_RUN. Les livraisons suivantes sont historiques (15/12, master `31ea129`) : P4 part code CODED (runbook de reprise + `just pki-recovery-runbook`, tests hors ligne), exercices réels et vue `nabla-site-alban` NOT_RUN ; P3 part code CODED (`just pki-cert-lifecycle`, états OK/J-60/J-30/J-7/EXPIRED et refus REVOKED via CRL, tests avec clés jetables), renouvellement, publication CRL et audit réels NOT_RUN ; P2 part code CODED (`just pki-csr-chain`, vérif. hors ligne CSR/certificat/CA, tests avec clés jetables), génération sur carte, signature Vault et non-exportabilité NOT_RUN ; P1 part code CODED (ADR PROPOSED + `just pki-trust-policy`, tests hermétiques), ADR non approuvée et labo isolé NOT_RUN ; P0 part code CODED (`just piv-slots-readonly`, tests hermétiques) ; recette matérielle NOT_RUN ; SAN/EKU, CRL/CDP et attestation restent à faire.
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
| P1 | ADR de confiance PKI : Root CA hors ligne, CA intermédiaire Vault, politiques de noms/EKU, rôles de signature, TTL, endpoints CA/CRL, sauvegarde/reprise, ACL et audit | **CODED / TESTED 21/12** : validation stricte des doublons JSON et types EKU, 8 tests hermétiques PASS (avant : 4 faux accords et 2 exceptions). ADR PROPOSED conservée ; CA/CRL et approbation opérationnelle **NOT_RUN**, [fiche de réception](recettes/pki-p1-confiance.md), aucun déploiement de confiance implicite |
| P2 | Prototype `ykman`/PKCS#11 : clé générée **sur la clé** ; CSR ; `pki/sign/<role>` ; import du seul certificat public, avec confirmation explicite | **CODED / TESTED 21/12** : certificat clientAuth + serverAuth refusé selon P1 (faux accord reproduit puis corrigé), 8 tests hors ligne PASS avec clés jetables ; [fiche de réception](recettes/pki-p2-chaine.md), génération sur carte, signature Vault et non-exportabilité **NOT_RUN** |
| P3 | Automatisation d'alertes J-60/J-30/J-7, renouvellement contrôlé, révocation et publication CRL ; inventaire sans identifiants personnels publics | **CODED / TESTED 21/12** : codes OpenSSL distingués des noms de certificat, erreur d’exécution non assimilée à expiration ; 7 tests hors ligne PASS (2 défauts reproduits puis corrigés). Audit, renouvellement et publication CRL **NOT_RUN** ; [fiche de réception](recettes/pki-p3-cycle-vie.md) |
| P4 | Runbooks de reprise : perte de la clé, remplacement, backup de la CA, indisponibilité Vault et restauration des données chiffrées ; publication de la vue architecturale dans `nabla-site-alban` | **CODED / TESTED 22/12** : statut d'exercice exigé entier après « Exercice : » (`NOT_DONE`, `UNDONE`, `DONE_UNKNOWN`, `NOT_RUN_EXTRA` refusés, 4 faux statuts reproduits puis corrigés) ; 7 tests PASS, `just pki-recovery-runbook` PASS. Exercices physiques et vue nabla-site-alban **NOT_RUN** ; [fiche de réception](recettes/pki-p4-reprise.md), aucune clé privée dans Git, logs ou Vault PKI |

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
