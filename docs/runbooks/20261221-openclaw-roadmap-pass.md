# Passe roadmap du 21 décembre 2026 — confiance PKI

## Pourquoi

P1, `docs/roadmap-vault-pki.md` : éviter qu'une politique de confiance ambiguë
soit annoncée valide. Base master `01688e4` (PR #26), réalisations P0–P4
antérieures conservées comme historiques, aucune CA ni carte consultée.

## Correction et preuves

Le validateur JSON conservait la dernière occurrence d'un champ : trois
contradictions (audit, durée feuille et EKU) donnaient `PKI_TRUST_POLICY_OK`.
Deux EKU structurés provoquaient une exception avant le refus attendu.
Contrôle du type avant conversion en ensemble et rejet de tous les doublons
JSON ajoutés ; sortie expurgée et schéma fermé conservés, aucune dépendance.

`AGENT_EXECUTION_MODE=offline python3 -m unittest discover -s tests -p test_pki_trust_policy.py -v` :
avant FAIL (3 échecs, 2 erreurs), après PASS (8 tests). Ces tests synthétiques
ne prouvent ni CA réelle ni disponibilité de CRL. La recette de confiance
est préparée, pas exécutée. Porte complète : voir rapport au SHA publié.

## Consolidation

- Statuts/preuves : ligne P1 actualisée, ADR PROPOSED conservée, fiche indexée
  et liée aux roadmaps ; tests locaux séparés du laboratoire NOT_RUN.
- Doublons/obsolètes : aucun nouveau validateur ; correction de l'existant,
  déclarations historiques non présentées comme réalisations de cette passe.
- Priorités : réceptions de secours P0 avant adoption PKI ; aucune écriture
  carte ou installation de confiance ne découle de cette correction.
- Robustesse : refus déterministe des entrées ambiguës au même périmètre.
  Performance NOT_RUN, aucune lenteur mesurée ; coder reprendra uniquement
  sur reproduction d'un besoin, pas de refactoring artificiel.

## Réceptions restantes

| item | classe | blocage | fiche de recette ou question |
| --- | --- | --- | --- |
| P1 | RUNTIME | NOT_RUN : labo PKI et accord de confiance indisponibles sur la devbox | Propriétaire et mainteneur PKI après revue ; [fiche](../recettes/pki-p1-confiance.md) (`docs/recettes/pki-p1-confiance.md`) |
