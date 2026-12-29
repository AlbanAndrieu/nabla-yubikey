# Réception — retour arrière local GPG

## Item

P0 — Définir un rollback local documenté et retester GPG.
[Procédure existante](../workstation-yubikey-gpg-vault-roadmap.md).
Deux contrats hors ligne revérifiés le 29/12 : syntaxe, interface et garde-fous,
pas une preuve d'exécution réelle du retour arrière.

## Préconditions

Responsable : propriétaire sur Workstation.
Déclencheur : revue et décision explicite de restauration du profil local.
Confirmer localement la bonne sauvegarde et l'absence d'opérations GPG en
cours ; ne jamais écraser un backup ni répéter un essai reader-port obsolète.
Le code refuse une configuration divergente : ne pas contourner ce refus.
Aucun accord d'écriture sur carte, PIN, slot ou service système.

## Commandes

```bash
# Aide seulement, sans lecture hôte :
bash scripts/workstation/manage-gpg-pcsc-shared.sh --help
```

Si le propriétaire autorise le retour à la sauvegarde historique vérifiée,
utiliser le mode `--rollback` du même script selon la procédure existante ;
il remplace la configuration locale et rafraîchit uniquement scdaemon.
Ce mode n'est ni un diagnostic readonly ni une commande à exécuter en devbox.
Après autorisation distincte de lecture carte, le mode `--verify` effectue
le retest borné. Aucun nouvel ordre de mutation n'est donné par cette fiche.

## Critères d'acceptation

Restauration comparée octet pour octet à la sauvegarde approuvée, aucun
changement étranger perdu. État GPG consigné séparément : restaurer les octets
ne signifie pas que la carte répond. Refus si sauvegarde absente, lien
symbolique ou configuration divergente. Aucun retry PIN ni restart pcscd.

## Reçu

- NOT_RUN : profil privé, sauvegarde et carte indisponibles dans la devbox.
- Date UTC, SHA exact, responsable et accords : à renseigner.
- Preuve de restauration et résultat du retest : à consigner séparément.
- Aucune configuration privée ni sortie brute dans le dépôt public.
