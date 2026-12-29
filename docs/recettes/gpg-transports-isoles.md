# Réception — comparaison des transports GPG isolés

## Item

P0 — Après sauvegarde de scdaemon.conf, tester une seule variable.
[Roadmap](../workstation-yubikey-gpg-vault-roadmap.md).
Part code existante revérifiée : trois tests hermétiques PASS le 29/12.

## Préconditions

Responsable : propriétaire sur Workstation.
Déclencheur : revue de la Draft et accord explicite d'essai matériel.
Sauvegarde privée vérifiée du profil existant, aucune signature/sauvegarde
GPG en cours, une seule carte identifiée localement. Aucun accord PIN,
écriture de slot, changement du profil courant ou restart système.
L'hypothèse reader-port historique n'est pas à répéter automatiquement.

## Commandes

```bash
# Contrôle des seuls prérequis, sans carte :
bash scripts/workstation/compare-gpg-card-transports.sh --check
# Seulement après autorisation matérielle spécifique, une carte à la fois :
bash scripts/workstation/compare-gpg-card-transports.sh --run
```

La seconde commande utilise deux profils temporaires sans clés importées ;
PCSC contient seulement `disable-ccid`, CCID est vide. L'essai PCSC partagé
reste une décision séparée ; ne pas ajouter de variable au même essai.

## Critères d'acceptation

Un résultat distinct pour chaque transport, erreurs et timeout non assimilés
à une détection. Profil courant et sauvegarde inchangés ; profils temporaires
supprimés après arrêt de leurs seuls agents. Aucun arrêt de pcscd, aucun PIN
ou export. Le code de sortie seul ne prouve pas que la carte a répondu.
Les résultats d'octobre sont historiques, pas une panne actuelle présumée.

## Reçu

- NOT_RUN : aucune carte ni permission d'essai matériel dans la devbox.
- Date UTC, SHA exact, accord, résultat par transport : à renseigner.
- État avant/après et nettoyage temporaire : à vérifier localement.
- Ne publier ni chemin privé, série, trousseau ni stderr brut.
