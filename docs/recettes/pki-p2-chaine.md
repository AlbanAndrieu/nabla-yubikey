# Réception — P2 chaîne CSR / certificat

## Item

P2 de la [roadmap Vault PKI](../roadmap-vault-pki.md) : faire correspondre
la demande de signature (CSR), le certificat signé et la CA approuvée.

## Préconditions

Responsable : propriétaire et mainteneur du laboratoire Vault.
Déclencheur : revue de la Draft, réception P1 et accords distincts pour
chaque génération sur carte de test, signature Vault et import public.
Cette fiche ne les autorise pas. Ne jamais utiliser la carte professionnelle,
écraser 9A/F9 ou exporter une clé privée. Conserver les secours indépendants.
Les trois variables ci-dessous sont des PEM publics de labo conservés
localement ; aucun certificat nominatif à publier.

## Commandes

```bash
just pki-csr-chain "$CSR_LAB_PEM" "$CERTIFICAT_LAB_PEM" "$CA_LAB_PEM"
```

Le contrôleur ne génère ni clé ni CSR, ne signe et n'importe rien. Les
étapes matérielles se font uniquement après accords par action, selon la
procédure du mainteneur du labo, pas via un prototype exécuté implicitement.

## Critères d'acceptation

Signature CSR, égalité des clés publiques, chaîne approuvée et usage
clientAuth valides. Tester aussi CSR incorrecte, CA étrangère et mauvais
usage. La non-exportabilité doit être établie séparément sur carte de test
avec les limites d'attestation documentées ; une égalité de clés publiques
ne prouve ni la génération sur carte ni la non-exportabilité.
Aucune réception complète si génération, signature, import ou attestation
restent non vérifiés. Aucun secret ne transite par Vault PKI ou Git.

## Reçu

- Statut : NOT_RUN, carte de test et laboratoire Vault indisponibles ici.
- Date UTC, SHA exact, responsable, accords par action : à renseigner.
- Chaîne, CSR, usage, génération sur carte, import public, non-exportabilité :
  statuts expurgés séparés, sans série, certificat nominatif ni clé privée.
