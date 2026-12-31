# Réception — PAM U2F avec deux clés

## Item

P2 — Enregistrer deux clés avant de rendre PAM U2F obligatoire.
Le [contrat PAM](contrat-pam.md) couvre la frontière entre dépôts ; cette
fiche couvre la réception des deux facteurs matériels, pas une activation.
Défaut conservateur : conserver la politique actuelle, aucune obligation
nouvelle ni inscription automatisée.

## Préconditions

Responsables : propriétaire et mainteneur ansible-workstation.
Déclencheur : revue puis accord distinct de lecture de configuration et
d'authentification. Session administrateur de secours indépendante ouverte,
procédure de retour arrière revue avant toute future modification PAM.
Le dépôt ne possède ni `/etc/pam.d` ni les rôles Ansible.

## Commandes

Après accord de lecture uniquement, audit décrit par le contrat existant :

```bash
grep -R -n -E 'pam_(u2f|yubico)|include|substack' /etc/pam.d
```

Conserver la sortie en privé. Le mainteneur doit relire la chaîne complète ;
ce filtre ne prouve ni deux inscriptions ni un secours fonctionnel.
Recevoir chaque clé déjà inscrite seule via le parcours d'authentification
approuvé par le mainteneur, puis le secours indépendant. Si une inscription
manque, arrêter : demande distincte au propriétaire et réalisation par
ansible-workstation, jamais de commande `pamu2fcfg` lancée par cette passe.
Aucun test de login générique susceptible de verrouiller une session.

## Critères d'acceptation

Deux identités matérielles distinctes reçues séparément sur le parcours
visé ; présence d'un fichier de mapping insuffisante. Secours indépendant
reçu avant toute obligation, retour arrière testé sous la responsabilité
du mainteneur. Les diagnostics conservent `pam_fallback=NOT_VERIFIED` tant
que cette réception n'est pas attestée ; aucun mode obligatoire activé ici.

## Reçu

- Statut : **NOT_RUN**, hôte, cartes et configuration privée hors devbox.
- Date UTC, SHA, accords et responsables : à renseigner.
- Résultats expurgés primaire, secours matériel et secours indépendant
  séparés ; aucune identité, mapping ni sortie brute publiée.
- Activation éventuelle : décision distincte, non autorisée par cette fiche.
