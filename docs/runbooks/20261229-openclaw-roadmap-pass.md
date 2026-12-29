# Passe roadmap du 29 décembre 2026

## Objectif et preuves

Priorité imposée `CI_ROUGE` avant les lots matériels : rétablir les contrôles
natifs sans modifier leur configuration. Base `b1c8a41` ; CI master
[51802112547](https://github.com/AlbanAndrieu/nabla-yubikey/actions/runs/51802112547) :
Tests hermétiques PASS, pre-commit FAIL à son étape de vérification.
`gh run view --log-failed` ne fournit pas de contenu ; le téléchargement des
logs échoue sur le stockage externe (proxy 403). Les métadonnées et
l'annotation GitHub attestent l'étape en échec, pas son détail.

Reproduction locale : `pre-commit run --all-files --show-diff-on-failure`
FAIL (`end-of-file-fixer`, cinq fichiers OpenSpec sans saut final).
Après correction native des cinq fins de fichiers, même commande PASS.
Aucun workflow, contrôle de sécurité, dépendance ou politique modifié.
La preuve locale ne constitue pas un résultat CI distant.

## Consolidation

- Statuts : PT-01 historique conservé ; PT-01/R2 spécifié mais non reçu.
- Doublons et obsolètes : la synthèse datée du 21/12 est remplacée ; les
  réceptions historiques ne sont pas attribuées à cette passe.
- Recommandation : avancer la tâche 1.1 hermétique PT-01/R2 après réparation
  de la CI ; contrat commun et réception réelle restent séparés.

## Dépendances externes

| Item | Classe | Blocage | Fiche de recette ou question |
| --- | --- | --- | --- |
| Lots matériels existants | RUNTIME | NOT_RUN : aucune carte ni autorisation de lecture matérielle dans la devbox | [Index des recettes Workstation](../roadmap-recettage.md), propriétaire |
| Journaux CI master | RUNTIME | Téléchargement des logs refusé par le proxy ; diagnostic reproduit localement | Métadonnées GitHub accessibles ; pas de contournement nécessaire pour corriger |
