# Réception — P3 cycle des certificats

## Item

P3 de la [roadmap Vault PKI](../roadmap-vault-pki.md) : distinguer échéance,
révocation prouvée et impossibilité de vérifier un certificat.

## Préconditions

Responsable : propriétaire et mainteneur du laboratoire Vault.
Déclencheur : revue de la Draft, réception P1 et accord de lecture des
certificats/CRL publics de laboratoire. Préparer séparément, avec accord,
les cas valide, J-60/J-30/J-7, expiré, révoqué et CRL invalide ; ne pas révoquer
un certificat de production. Renouvellement, publication CRL et changement
d'audit ne sont pas autorisés par cette fiche.

## Commandes

```bash
just pki-cert-lifecycle "$CERTIFICAT_LAB_PEM"
just pki-cert-lifecycle "$CERTIFICAT_LAB_PEM" "$CA_LAB_PEM" "$CRL_LAB_PEM"
```

Répéter avec chaque fixture publique de labo, sans clé privée. La première
commande ne prouve aucune absence de révocation. Aucun réseau ni écriture
Vault n'est effectué ; la publication CRL et les alertes réelles se reçoivent
séparément avec le mainteneur de l'infrastructure.

## Critères d'acceptation

États attendus OK/J-60/J-30/J-7/EXPIRED ; codes 0 pour OK/J-60, 1 sinon.
REVOKED exige le diagnostic OpenSSL de révocation, pas un nom contenant
« revoked ». Un défaut d'exécution ne vaut pas expiration. CRL invalide ou
chaîne incorrecte bloquent la validation. Prouver séparément la réception
des alertes, le renouvellement contrôlé, l'accessibilité/cache CRL et la
corrélation d'audit ; sans ces preuves P3 reste ouvert.

## Reçu

- Statut : NOT_RUN, laboratoire, publication CRL et audit indisponibles ici.
- Date UTC, SHA exact, responsable et accords : à renseigner.
- États/codes expurgés par scénario ; alertes, renouvellement et audit :
  résultats séparés, aucun sujet, série ou PEM nominatif publié.
