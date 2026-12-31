# Réception — GNOME Keyring sans dépendance circulaire

## Item

P2 — Étudier le déverrouillage du trousseau sans dépendance au login FIDO2.
Le [plan matériel](../runbooks/yubikey-capabilities-completion-plan.md)
rappelle qu'un login FIDO2 ne déverrouille pas automatiquement le trousseau.
Défaut appliqué : conserver le déverrouillage manuel indépendant du trousseau ;
aucune automatisation nouvelle ni mot de passe vide.

## Préconditions

Responsables : propriétaire et mainteneur ansible-workstation.
Déclencheur : revue puis accord de lecture des chaînes PAM et essai manuel
dans une session de test isolée, avec un compte de secours indépendant.
Aucun secret du trousseau nécessaire au login, à la récupération du PIN ou
au démarrage du mécanisme qui doit ouvrir ce même trousseau.

## Commandes

Après accord de lecture uniquement, le mainteneur examine les chaînes PAM :

```bash
grep -R -n -E 'pam_(gnome_keyring|u2f)|include|substack' /etc/pam.d
```

Conserver la sortie en privé et relire les chaînes complètes ; le filtre ne
prouve pas le déverrouillage. Dans la session de test approuvée, observer
séparément : login FIDO2, état verrouillé du trousseau, ouverture manuelle
avec son secret propre, puis secours sans carte. Ne pas extraire de secret
par `secret-tool`, ne pas vider le trousseau et ne pas changer son mot de passe.
Aucun script d'auto-unlock ajouté. L'alternative utilisant le mot de passe
de session via PAM ne peut être étudiée que si ce mot de passe est réellement
fourni au parcours ; une signature FIDO2 ne le restitue pas.

## Critères d'acceptation

Matrice de dépendances relue, aucun cycle login → trousseau → login.
Login FIDO2 et déverrouillage du trousseau attestés séparément, secours sans
carte reçu. Le déverrouillage manuel reste le défaut réversible ; toute
modification PAM appartient à ansible-workstation après décision distincte.
La présence d'un service GNOME ou d'un agent SSH ne constitue pas une preuve.

## Reçu

- Statut : **NOT_RUN**, session graphique et trousseau privés hors devbox.
- Date UTC, SHA, accords et responsables : à renseigner.
- Login, trousseau et secours : résultats expurgés séparés, aucun contenu publié.
- Aucun changement de PAM, de secret, de session ou de service autorisé ici.
