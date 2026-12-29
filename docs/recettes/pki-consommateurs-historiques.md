# Réception — consommateurs historiques de la CA PIV

## Item

P1 — Recenser les consommateurs historiques de la CA PIV expirée.
CA signifie autorité de certification ; [roadmap GPG/PKI](../workstation-yubikey-gpg-vault-roadmap.md).
Un inventaire de slots PIV ne recense pas les applications qui font confiance
à leurs certificats. Aucun scan réseau ou export matériel automatique ajouté.

## Préconditions

Responsable : propriétaire et mainteneurs PKI/applications.
Déclencheur : revue de la Draft puis accord de lecture des configurations
privées et certificats publics déjà disponibles localement. Pas d'accès
carte requis par cette fiche, ni nouvelle exposition réseau.

## Commandes

Sur un certificat historique public déjà fourni et vérifié par le propriétaire :

```bash
openssl x509 -in "$HISTORICAL_CA_PUBLIC" -noout -dates
```

Cette lecture ne prouve ni provenance PIV ni confiance des applications.
Revue privée par chaque mainteneur : magasin de confiance réellement utilisé,
référence du certificat, chaînes acceptées, usage, état actif/retiré/inconnu,
responsable et dernier test daté. Conserver noms, chemins et empreintes privés.
Ne pas exécuter de recherche globale HOME ni tenter de connexion aux services.

## Critères d'acceptation

Matrice privée complète pour le périmètre déclaré et confirmée par chaque
mainteneur ; absence de preuve = inconnu, pas consommateur absent. Distinguer
certificat expiré, confiance configurée et authentification effectivement
acceptée. Ne jamais réinstaller la CA expirée pour rendre un test vert.
Le slot 9A et les consommateurs restent inchangés ; migrations séparées.

## Reçu

- Statut : **NOT_RUN**, configurations et certificats historiques hors devbox.
- Date UTC, SHA exact, accords et responsables : à renseigner.
- Périmètre, nombre de consommateurs revus et inconnus : reçu expurgé.
- Dates et limites vérifiées : à renseigner sans empreinte ou sortie brute.
- Aucune suppression, rotation, confiance système ou modification PIV autorisée.
