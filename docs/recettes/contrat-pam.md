# Réception — Contrat inter-dépôts pour PAM / dépendances YubiKe

## Item

P0 — Contrat inter-dépôts pour PAM / dépendances YubiKe. [Roadmap active](../roadmap.md) et
[trace de la passe](../runbooks/20261220-openclaw-roadmap-pass.md).
Statut de réception : **NOT_RUN** ; fiche préparée hors ligne, pas de preuve matérielle.

## Préconditions

Accord explicite de lecture de la configuration d’authentification sur Workstation et preuve d’un secours indépendant. Pas de lancement si une lecture nécessite une élévation non accordée.

Responsable : Mainteneur ansible-workstation et propriétaire.
Déclencheur : revue de la PR Draft puis accord explicite pour la réception
concernée. Cette fiche n'accorde aucune mutation ni accès supplémentaire.

## Commandes

Après accord, audit local en lecture seule des directives PAM :

```bash
grep -R -n -E 'pam_(u2f|yubico)|include|substack' /etc/pam.d
```
La sortie et les noms de comptes restent privés. Le mainteneur doit relire
les chaînes PAM complètes et les rôles Ansible associés : ce filtre n'est
ni un audit exhaustif ni une preuve de secours. Consigner l'impossibilité
de lecture sans corriger les permissions. Voir le
[contrat Workstation](../roadmap-workstation-yubikey.md).
Aucune activation PAM, écriture dans `/etc/pam.d` ou connexion automatique.

## Critères d'acceptation

Revue des chaînes d’authentification attestée par le mainteneur et secours attesté par le propriétaire avec autorisation distincte. Les tests du dépôt laissent `pam_fallback=NOT_VERIFIED` ; ils ne certifient pas la configuration hôte.

## Reçu

- Statut : NOT_RUN (devbox sans accès matériel/hôte autorisé ; dépendances
  externes non disponibles dans cette passe).
- Date UTC, SHA exact du dépôt et éventuel SHA externe : non renseignés.
- Accord et responsable d'exécution : à renseigner avant la réception.
- Commandes réellement exécutées, codes de sortie et statuts expurgés : à renseigner.
- Portée, limites et volets non exécutés : à renseigner, jamais de PASS implicite.
- Aucun secret, série, empreinte personnelle, chemin privé ou sortie brute dans Git.
