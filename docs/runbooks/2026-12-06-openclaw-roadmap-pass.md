# Passe roadmap OpenClaw — 2026-12-06

| item | classe | blocage | question ou commande de réception |
| --- | --- | --- | --- |
| CI master (fcfd78b) non vérifiée | DÉCISION | Preuve observée : le dépôt n'a pas de `.github/workflows/`, `gh run list` est vide et `check-runs` renvoie 0 pour fcfd78b. Aucune CI exacte n'existe, donc master n'est ni verte ni rouge. Le coder ne modifie pas les workflows. | Le propriétaire veut-il ajouter un workflow CI ? Sinon, accepter la porte locale `AGENT_EXECUTION_MODE=offline just test` comme seule preuve. Vérification : `gh run list --branch master --commit <sha>`. |

Preuve locale : `export AGENT_EXECUTION_MODE=offline && just test` PASS sur cdc5fd9 (hors ligne, sans recette matérielle).
