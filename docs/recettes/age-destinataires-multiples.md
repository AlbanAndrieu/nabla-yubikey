# Réception — age-plugin-yubikey et destinataires multiples

## Item

P2 — Identifier les slots PIV libres et tester plusieurs destinataires age.
Réutiliser l'inventaire existant et le [handoff PIV82](../runbooks/yubikey-piv82-aes256-handoff.md).
Ne pas confondre restauration age/SOPS et inventaire d'un slot.

## Préconditions

Responsable : propriétaire sur Workstation. Déclencheur : revue puis accord
explicite de lecture carte ; accord distinct pour déchiffrement, PIN/toucher.
Une carte à la fois, rôle et identité attendus vérifiés localement.
Destinataires et identités du plugin déjà existants, reçus en privé ; aucune
inscription, génération, migration SOPS ni écriture PIV permise ici.
Si un slot ou une identité manque, arrêter et conserver NOT_RUN.

## Commandes

Après accord de lecture, utiliser le numéro attendu fourni en privé :

```bash
just piv-slots-readonly "$YUBIKEY_SERIAL_APPROVED"
```

La sortie contient l'identité du périphérique : elle reste privée ; seuls
les états par rôle et slot sont expurgés dans le reçu. `UNKNOWN` n'est jamais
un slot libre ; `EMPTY_CONFIRMED` n'autorise pas à le provisionner.

Après accord cryptographique, dans un répertoire temporaire privé préparé
par l'opérateur, chiffrer seulement une fixture synthétique pour les deux
destinataires publics approuvés, puis déchiffrer séparément avec chaque
carte seule et son identité existante. Variables privées validées au préalable :

```bash
age -r "$RECIPIENT_PRIMARY" -r "$RECIPIENT_BACKUP" -o "$FIXTURE_AGE" "$FIXTURE_CLEAR"
age -d -i "$IDENTITY_APPROVED" -o "$FIXTURE_RESULT" "$FIXTURE_AGE"
cmp "$FIXTURE_CLEAR" "$FIXTURE_RESULT"
```

Les chemins visent uniquement ce répertoire, jamais un fichier de production ;
aucun écrasement d'identité ou de coffre. Arrêt au premier refus de PIN, sans
réessai automatique. Nettoyage des fichiers jetables par l'opérateur.
Le test logiciel existant ne prouve pas l'interopérabilité du plugin matériel.

## Critères d'acceptation

Inventaire reçu pour les deux cartes ; un seul chiffré est déchiffrable
séparément par chacune sans l'autre. Destinataires distincts confirmés
localement ; indépendance du secours conservée. Aucun destinataire SOPS
modifié avant ces preuves et une décision distincte de migration.

## Reçu

- Statut : **NOT_RUN**, cartes et identités privées hors devbox.
- Date UTC, SHA, accords et responsable : à renseigner.
- Inventaire, comparaison de fixture primaire et secours : résultats séparés.
- Aucune série, identité, destinataire, chemin privé ou sortie brute publié.
