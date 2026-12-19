# Passe du 19/12/2026 — contrat Compose

## Pourquoi et résultat

Lot 8, P2, `docs/roadmap.md` : évaluer une intégration épinglée à un commit
immuable, sans ajout automatique de submodule ni données runtime. Le
comparateur de contrat existant inspecte l'arbre syntaxique Python (AST),
sans importer ni exécuter le code examiné. Un retour de fonction interne
était pris à tort pour le dictionnaire de `snapshot()` : résultat
`SCHEMA_MATCH` alors que `snapshot()` ne renvoyait rien.

Le comparateur exige désormais un unique retour final direct. Un retour
conditionnel sans solution de repli est également refusé. C'est une
validation conservative de forme, pas une preuve d'exécution du code.

- Avant : 5 tests existants PASS ; nouveau test de retour imbriqué FAIL
  (`SCHEMA_MATCH` au lieu de `NO-GO`).
- Après : `AGENT_EXECUTION_MODE=offline python3 -m unittest discover -s tests
  -p 'test_compose_contract_parity.py' -v` : 7 tests PASS.
- `runtime_parity_verified=false` et `hardware_mutation_authorized=false`
  restent inchangés ; aucune dépendance ajoutée.
- La porte complète est exécutée par `pass-triage check` au commit exact.

## Consolidation

La ligne du lot 8 et la réconciliation de la roadmap distinguent désormais
le code vérifié et la décision externe. Les preuves de lots déjà fusionnés
ne sont pas comptées comme livraisons de cette passe. Les anciennes pages
`docs/migration.md` et `docs/migrations/` restent des traces datées de
l'extraction : la roadmap courante est la référence de statut. Aucun nouveau
mécanisme de checkout n'est nécessaire avant la décision du propriétaire.
Priorité suivante : décider du consommateur et du SHA, puis réceptionner
le contrat dans la PR Compose correspondante, sans mise à jour automatique.

## Dépendances précises

| item | classe | blocage | question ou commande de réception |
| --- | --- | --- | --- |
| 8 — intégration dans Compose | DÉCISION | Aucun SHA d'intégration ni consommateur Compose approuvé ; le test synthétique ne prouve pas un déploiement | Propriétaire : approuver ou refuser un consommateur `security/nabla-yubikey` épinglé au SHA testé, dans une PR Compose séparée ; mainteneur Compose : implémenter seulement après cette décision |
| 8 — intégration dans Compose | RUNTIME | `just compose-contract` et `just parity-tests` NOT_RUN contre Compose : checkout source compatible absent, copies historiques retirées depuis Compose #317 | Après décision, mainteneur Compose : choisir une source de référence de confiance, puis sur Workstation `COMPOSE_ROOT=/chemin/checkout-reference just compose-contract` et `COMPOSE_ROOT=/chemin/checkout-reference just parity-tests` ; ne pas confondre ces tests simulés avec la recette matérielle |

Matériel, NFS, secrets et déploiement : NOT_RUN, hors périmètre de la devbox.
Pas d'optimisation de performance : aucun besoin mesuré ; la robustesse du
contrat est l'amélioration cohérente de cette passe.
