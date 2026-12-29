# OpenSpec — nabla-yubikey

CLI local épinglé à **2.4.1**, Node.js 22.20+ (24 recommandé). Depuis un clone isolé, sans installation globale ni skill externe :

```bash
npm ci --prefix openspec/tooling --ignore-scripts --no-audit --no-fund
OPENSPEC_TELEMETRY=0 ./openspec/tooling/node_modules/.bin/openspec validate --all --strict --no-interactive
```

[AGENTS.md](../AGENTS.md) et [roadmap](../docs/roadmap.md) restent les autorités de sécurité et priorité. Les contrats OpenSpec sont des cibles ; `[CODE]` signifie tâche hermétique réalisable hors ligne, sans accès matériel ni secret. Les tâches sans étiquette restent conditionnées à la preuve. Ne cocher qu'avec preuve propre, archiver seulement après recette revue. La validation structurelle ne remplace jamais `just test` ni la réception matérielle réservée.

| IDs | Changement |
| --- | --- |
| PT-01/R2 | [receive-pass-routing-pt01](changes/receive-pass-routing-pt01/tasks.md) |

Le profil PT-01 et la gate locale reçus le 11/12 restent acquis. L'extension R2 concerne seulement la nouvelle architecture de routage ; le reste de la roadmap n'est pas migré par ce lot. Aucun accès hôte, matériel, activation, merge ou installation automatique.
