# Réception — catalogue de conformité

## Item

P2 — Intégrer les preuves autorisées au catalogue sécurité.
[Roadmap Workstation](../roadmap-workstation-yubikey.md).

## Préconditions

Responsable : propriétaire et mainteneur du catalogue sécurité.
Déclencheur : revue de la Draft et déclaration expurgée approuvée par le
propriétaire. Aucun numéro de série, empreinte, chemin, URL ou secret.
Aucune lecture de carte nécessaire au validateur ; observations matérielles
éventuelles soumises à une autorisation distincte.

## Commandes

```bash
just compliance-catalog-entry "$COMPLIANCE_JSON"
```

Le fichier local suit le [schéma fermé](../../scripts/workstation/build-compliance-catalog-entry.py) :
cinq booléens, version du schéma, facteur de forme énuméré, version majeure
du firmware et date chaîne `AAAA-MM-JJ`. Le mainteneur effectue ensuite
l'ingestion dans son catalogue selon son propre contrat, hors de ce dépôt.

## Critères d'acceptation

`COMPLIANCE_ENTRY_OK` et entrée `source=owner-declared` sans identité unique.
Les doublons JSON, types structurés inattendus et dates hors format sont
refusés sans traceback ni contenu sensible. Les booléens faux restent des
observations valides, pas des preuves de conformité positive. Le validateur
ne prouve ni l'état réel d'une carte ni la réception par le catalogue.

## Reçu

- Statut : NOT_RUN, déclaration réelle et catalogue externe indisponibles ici.
- Date UTC, SHA testé, responsable et accord : à renseigner.
- Résultat local expurgé puis reçu d'ingestion séparé : non reçus.
- Portée matérielle : non vérifiée ; ne publier aucune sortie brute.
