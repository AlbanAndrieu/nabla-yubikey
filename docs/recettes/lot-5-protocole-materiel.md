# Réception — 5 — protocole matériel

## Item

P1 — 5 — protocole matériel. [Roadmap active](../roadmap.md) et
[trace de la passe](../runbooks/20261220-openclaw-roadmap-pass.md).
Statut de réception : **NOT_RUN** ; fiche préparée hors ligne, pas de preuve matérielle.

## Préconditions

Accord explicite de lecture matérielle, carte cible identifiée localement, une seule carte connectée. Garder PIN, numéros de série et sorties brutes privés. Arrêter si identité ou compteurs illisibles ; aucune tentative PIN.

Responsable : Propriétaire sur Workstation.
Déclencheur : revue de la PR Draft puis accord explicite pour la réception
concernée. Cette fiche n'accorde aucune mutation ni accès supplémentaire.

## Commandes

```bash
just applets-readonly
# Optionnel, après accord PIV explicite ; variable locale privée déjà définie :
just piv-slots-readonly "$YUBIKEY_SERIAL_LOCAL"
```
Répéter avec chacune des deux cartes seule. Lire le champ JSON `status` :
un code de sortie 0 peut seulement signifier « rapport émis ».
Voir [inventaire](../runbooks/inventaire-applets.md) ; la confirmation de
0x82 reste séparée, aucune écriture PIV n'est autorisée par cette fiche.

## Critères d'acceptation

Les deux cartes sont identifiées et les compteurs OpenPGP/PIV sont lisibles et non contradictoires. Un `NO-GO` bloque la réception ; l’absence de certificat ne prouve pas un slot vide. Ne pas déclarer 0x82 vide sans sa preuve distincte.

## Reçu

- Statut : NOT_RUN (devbox sans accès matériel/hôte autorisé ; dépendances
  externes non disponibles dans cette passe).
- Date UTC, SHA exact du dépôt et éventuel SHA externe : non renseignés.
- Accord et responsable d'exécution : à renseigner avant la réception.
- Commandes réellement exécutées, codes de sortie et statuts expurgés : à renseigner.
- Portée, limites et volets non exécutés : à renseigner, jamais de PASS implicite.
- Aucun secret, série, empreinte personnelle, chemin privé ou sortie brute dans Git.
