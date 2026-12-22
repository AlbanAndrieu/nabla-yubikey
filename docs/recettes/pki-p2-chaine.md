# Réception P2 — chaîne CSR / certificat

## Item

[Roadmap PKI P2](../roadmap-vault-pki.md). Une CSR est une demande de
certificat contenant la clé publique ; le contrôle ne démontre pas où
la clé privée a été générée ni sa non-exportabilité.

## Préconditions

Responsable : propriétaire et mainteneur PKI sur Workstation.
Déclencheur : revue de la Draft au SHA testé, artefacts publics de labo
préexistants et accord explicite de lecture. Aucune génération, signature
Vault, import, PIN ou opération de carte autorisés par cette fiche.
Ces mutations exigent chacune un accord matériel distinct sur clé de test,
après preuve des sauvegardes ; ne jamais toucher au slot 9A existant.

## Commandes

Contrôle local avec CSR, certificat feuille et chaîne CA publics revus :

```bash
just pki-csr-chain "$CSR_PUBLIC" "$CERT_PUBLIC" "$CA_PUBLIC"
```

Ne publier ni chemins privés, noms, séries, ni artefacts bruts. Le fichier
CA doit fournir une chaîne de confiance adaptée au laboratoire.

## Critères d'acceptation

Signature CSR valide, clé publique identique à celle du certificat,
chaîne valide pour client TLS, clientAuth obligatoire et aucun usage hors
politique P1 (clientAuth, emailProtection, codeSigning). Tester aussi une
mauvaise CA, une CSR d'une autre clé et un certificat à usage interdit.
Une preuve distincte sur carte de test doit établir génération sur carte et
non-exportabilité ; le résultat hors ligne ne vaut pas attestation matérielle.

## Reçu

NOT_RUN : YubiKey de test, Vault et preuve d'attestation indisponibles ici.
À renseigner : SHA, date, responsable, résultats expurgés et limites ; ne
marquer ACCEPTED qu'après réception matérielle autorisée séparément.
