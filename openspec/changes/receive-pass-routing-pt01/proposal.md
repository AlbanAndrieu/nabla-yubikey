# Proposition — Réception du routage commun PT-01/R2

## Why

Le profil YubiKey du moteur commun et `just test` sont reçus historiquement le 11/12. La séparation CPU / GPT-4.1 documentaire / Astra code et l'exécution OpenHands doivent maintenant être recettées sans rouvrir ces acquis ni exposer le matériel ou les secrets.

## What Changes

- Décliner le [contrat canonique PT-01/R2](https://github.com/AlbanAndrieu/nabla-openclaw/blob/master/openspec/changes/complete-factory-pass-triage/design.md) sur les faits, tâches OpenSpec et gates hermétiques YubiKey.
- Refuser les demandes de carte physique ou de secrets avant tout appel à un modèle.
- Conserver les preuves historiques, tester le nouveau routage avec fixtures synthétiques, sans nouveau moteur ni ordonnanceur.

## Capabilities

### New Capabilities

- `yubikey-pass-routing` : réception du contrat commun dans le périmètre YubiKey hors ligne.

## Impact

Profil existant de nabla-openclaw, gate `just test`, tests et docs YubiKey ; aucun changement de clé, de carte, de coffre, de droits ni d'installation.
