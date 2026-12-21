# ADR — Confiance PKI : Root CA hors ligne, CA intermédiaire Vault (proposé)

**Statut : PROPOSED — 14 décembre 2026.** Ne déploie rien : aucun certificat, slot, PIN/PUK ni secret n'est modifié. Référence : [roadmap-vault-pki](../roadmap-vault-pki.md), priorité P1.

## Décision proposée

1. **Root CA hors ligne** : clé protégée matériellement, jamais connectée au réseau, utilisée seulement pour signer la CA intermédiaire (TTL racine > intermédiaire).
2. **CA intermédiaire dans Vault PKI** : signe uniquement des CSR ; Vault ne reçoit jamais de clé privée PIV (la clé reste dans la YubiKey).
3. **Politique de noms et EKU** : contraintes de nom (name constraints) sur l'intermédiaire ; EKU des certificats feuilles limités à `clientAuth`, `emailProtection`, `codeSigning`, `clientAuth` obligatoire pour l'authentification 9A. Pas de `serverAuth` ni `anyExtendedKeyUsage`.
4. **TTL** : racine > intermédiaire > feuille ; feuille ≤ 398 jours.
5. **Endpoints CA/CRL** : accessibles aux validateurs cibles ; prochaine mise à jour de CRL ≤ 168 h ; tester révocation, cache et indisponibilité.
6. **Sauvegarde/reprise** : sauvegardes de la CA et procédure unseal/restore Vault chiffrées, séparées, vérifiées.
7. **ACL et audit** : moindre privilège sur `pki/sign/<role>` ; journal d'audit activé.

## Contrôle hors ligne

`just pki-trust-policy <fichier.json>` valide une déclaration au schéma fermé `vault-pki-trust/v1` (huit booléens obligatoires, trois TTL en jours, délai CRL, liste d'EKU). Sortie `PKI_TRUST_POLICY_OK` ou `PKI_TRUST_POLICY_REFUSED:<raison>`. C'est une déclaration humaine : elle ne prouve pas l'état réel de la CA.

Les champs JSON répétés (même identiques) sont refusés ; les EKU doivent être
des chaînes uniques, sans objet ni liste imbriqués. Un refus reste expurgé et
ne vaut jamais une vérification du labo. [Fiche de réception P1](../recettes/pki-p1-confiance.md).

## Hors périmètre / non fait

- Approbation de cet ADR : propriétaire (DÉCISION).
- CA et CRL validées en labo isolé : NOT_RUN (RUNTIME).
- Le certificat professionnel reste sous la PKI d'entreprise ; aucune CA personnelle dans Entra ID sans validation IAM.
