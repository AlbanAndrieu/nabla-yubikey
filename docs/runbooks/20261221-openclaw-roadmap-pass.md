# Passe roadmap du 21 décembre 2026 — confiance PKI

## Pourquoi

P1, `docs/roadmap-vault-pki.md` : éviter qu'une déclaration contradictoire
valide une politique de confiance PKI (infrastructure à clés publiques).
Base master `01688e4`, PR #26 fusionnée : les validateurs P1–P4 et les
premières fiches de réception sont historiques, pas créés par cette passe.

## Correction et preuve P1

Le lecteur JSON retenait silencieusement le dernier champ : cinq déclarations
avec doublons, dont audit désactivé puis activé, annonçaient un faux accord.
Les usages étendus de certificat (EKU) contenant un objet ou une liste
provoquaient quatre exceptions non gérées avant validation du type.

Commande : `AGENT_EXECUTION_MODE=offline python3 -m unittest discover -s tests -p test_pki_trust_policy.py -v`.
Avant : FAIL (5 échecs, 4 erreurs). Après : PASS, 8 tests. Les doublons identiques
sont aussi refusés ; codes et sorties expurgées conservés, aucun nouveau paquet.
La validation du type précède désormais la déduplication des EKU.

## Consolidation

- Statuts et preuves : ligne P1 actualisée, réception structurée et indexée ;
  ADR toujours PROPOSED, aucun état du labo déduit des tests.
- Doublons/obsolètes : base master et réalisations historiques réconciliées ;
  pas de second validateur ou copie de procédure de provisioning.
- Priorités : conserver les réceptions matérielles P0 et les secours avant
  toute écriture ; P1 en labo isolé avant prototype P2 matériel.
- Robustesse réalisée au même périmètre, pas de refactoring transversal
  artificiel. Performance NOT_RUN : aucune lenteur reproduite ; coder ne
  reprendra une optimisation qu'après mesure d'un problème sur cet item.

## Réception restante

| item | classe | blocage | fiche de recette ou question |
| --- | --- | --- | --- |
| P1 | RUNTIME | NOT_RUN : labo et preuves CA/CRL réelles absents sur devbox | Propriétaire et mainteneur PKI après revue ; [fiche](../recettes/pki-p1-confiance.md) (`docs/recettes/pki-p1-confiance.md`) |

L'approbation de l'ADR n'est pas simulée. Le défaut proposé reste l'absence
de déploiement de confiance ; toute mutation matérielle, signature ou
publication requiert un accord distinct, non donné par la passe.
