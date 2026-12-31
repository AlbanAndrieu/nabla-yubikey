# Réception — correspondance du certificat CA historique

## Item

P1 — Vérifier si un fichier CA historique existe et correspond à la clé
publique PIV ; [roadmap](../workstation-yubikey-gpg-vault-roadmap.md).
Une correspondance publique ne prouve ni sauvegarde restaurable ni possession
de la clé privée. Aucun scan du HOME ni export de carte dans cette recette.

## Préconditions

Responsable : propriétaire et mainteneur PKI.
Déclencheur : revue de la Draft et fourniture volontaire de deux fichiers
publics déjà disponibles, certificat CA historique et clé publique PIV PEM.
Leur provenance doit être vérifiée localement ; sans ces fichiers, NOT_RUN.
Les variables ci-dessous désignent seulement ces fichiers publics approuvés,
jamais une clé privée ou un coffre. Aucune recherche automatique de fichier.

## Commandes

Comparer les représentations DER des clés publiques dans un répertoire
éphémère privé ; ne pas publier leurs empreintes ni les chemins. Le
sous-processus arrête la comparaison si une extraction échoue.

```bash
bash -euo pipefail -c '
  umask 077
  d=$(mktemp -d)
  trap '\''rm -rf -- "$d"'\'' EXIT
  openssl x509 -in "$HISTORICAL_CA_PUBLIC" -noout -pubkey |
    openssl pkey -pubin -outform DER > "$d/ca.der"
  openssl pkey -pubin -in "$PIV_PUBLIC_KEY" -outform DER > "$d/piv.der"
  test -s "$d/ca.der" && test -s "$d/piv.der"
  if cmp -s "$d/ca.der" "$d/piv.der"; then
    echo PUBLIC_KEY_MATCH
  else
    echo PUBLIC_KEY_MISMATCH
    exit 1
  fi
'
```

Aucune commande YubiKey, GPG ou réseau. L'expiration du certificat se vérifie
séparément selon la [fiche consommateurs](pki-consommateurs-historiques.md).

## Critères d'acceptation

Deux extractions réussies et clés publiques identiques avec provenance
confirmée. Une erreur ou un fichier absent ne vaut jamais égalité ; un accord
ne vaut ni certificat encore valide, ni restauration, ni capacité de signature.
Ne pas réinstaller la CA expirée ni changer le slot 9A ou la confiance système.

## Reçu

- Statut : NOT_RUN, fichiers publics historiques approuvés absents de la devbox.
- Date UTC, SHA exact, accords, provenance et responsable : à renseigner.
- Résultat expurgé : égalité, divergence ou extraction impossible ; jamais
  une sortie brute, un identifiant matériel, une empreinte ou un chemin privé.
- Tests locaux du comparateur CSR/certificat existant : preuve distincte,
  sans réception de ces fichiers historiques ni de la carte.
