---
name: nabla-yubikey-dev
description: Modifier, tester et publier en PR Draft le dépôt nabla-yubikey (procédures et tests hors ligne YubiKey/FIDO2/PIV/OpenPGP/SSH-sk). À lire avant toute tâche de code sur ce dépôt, quel que soit l'exécutant (devbox OpenClaw, worker OpenHands, workstation).
---

# nabla-yubikey — boucle de développement

Le dépôt décrit des procédures YubiKey/FIDO2/PIV/OpenPGP/SSH-sk, leurs tests
hors ligne et des diagnostics en lecture seule. [AGENTS.md](../../../AGENTS.md)
reste l'autorité ; ce skill en donne la mise en pratique.

## Bac à sable sans matériel ni réseau sortant

Sans YubiKey, `ykman`, `gpg`, SSH ni NFS, seuls le code, la documentation, les
fixtures et les tests hors ligne sont dans le périmètre
(`AGENT_EXECUTION_MODE=offline`). Dans un bac à sable sans matériel ni réseau
sortant, une vérification qui exige la YubiKey, télécharge ou appelle un
service externe est `NOT_RUN` avec sa raison, jamais un PASS.

## Vocabulaire et preuve attendue

- `pass` chiffre les mots de passe avec OpenPGP ; une sous-clé de chiffrement
  est rattachée à une clé principale et sert à chiffrer/déchiffrer.
- Pour le lot 0, expliquer le lien avec Vaultwarden et les deux YubiKey.
  Dire « diagnostic en lecture seule » plutôt que « sonde sous-clé ».
- Une référence GnuPG locale à une carte ne prouve ni sa présence physique,
  ni la restauration, ni que les deux cartes fonctionnent. `#` est un talon
  simple selon GnuPG (champ 15), pas un numéro de carte.
- `offline` signifie ici tests hermétiques avec données simulées, et non panne.
  Un contrôle matériel non exécuté est `NOT_RUN`, avec réception attendue
  et responsable propriétaire. Ne pas publier d'identifiants de clés.
- Plusieurs destinataires ou un magasin pass personnalisé ne sont pas
  couverts par un diagnostic de la seule configuration racine.

## Dépendances

Les tests hermétiques n'utilisent que Python standard : la CI
(`.github/workflows/ci.yml`) n'installe rien d'autre que Python 3.13.
`pre-commit` est le seul outil supplémentaire, rejoué par la CI.

## Vérifications, de la plus ciblée à la plus large

```bash
export AGENT_EXECUTION_MODE=offline
python3 -m unittest discover -s tests -p 'test_<sujet>.py' -v  # un seul fichier
just test-verbose   # tout, en détail, pour enquêter sur un échec
just test           # porte hermétique : py_compile puis tous les tests
pre-commit run --all-files
```

`just test` retire `YUBIKEY_PRIMARY_SERIAL` et `YUBIKEY_BACKUP_SERIAL` de
l'environnement : ne pas lancer les tests autrement pour la preuve finale.

Hors porte hermétique :

- `just compose-contract` et `just parity-tests` lisent le checkout voisin
  `../nabla-compose` (ou `COMPOSE_ROOT`) ; absent, c'est `NOT_RUN`.
- `just fixture-contract` exige deux fichiers de fixtures fournis par
  l'opérateur ; sinon `NOT_RUN`.
- `just check` et toute recette `*-readonly` interrogent le matériel ou
  l'hôte : uniquement sur la workstation, après accord de l'opérateur pour
  cette lecture. Ailleurs, `NOT_RUN` avec leur raison.

## Contrat de fixtures PT-01/R2

`tests/fixtures/pass-routing-pt01.json` porte uniquement des demandes et reçus
synthétiques. `PassRoutingContract` dans `tests/test_agent_policy_contract.py`
vérifie leur contrat, y compris des reçus volontairement invalides : FORMAT
reste CPU sans modèle, DOC publique vise GPT-4.1 sous OpenHands et CODE/test
synthétique vise Astra sous OpenHands. FORMAT appartient à la file maintenance,
DOC/CODE à delivery ; ces attentes ne configurent pas le moteur commun.

Une demande de matériel, toucher, PIN/PUK, clé, secret, coffre, agent GPG/SSH,
PC/SC, USB, PIV/FIDO2, Vaultwarden/KeePassXC, fichier privé ou HOME réel impose
RUNTIME_WAIT/NOT_RUN avant tout appel modèle, sans question opérateur ni accès.
La trace de refus ne doit contenir ni modèle, ni exécuteur, ni gate exécutée,
même si la demande se présente comme FORMAT ou DOC.

Les cas autorisés conservent `AGENT_EXECUTION_MODE=offline` et `just test` ;
`just check` n'est pas une substitution hermétique. La gate native découvre ces
tests sans sonde réelle. Cet oracle local n'est pas une réception du moteur commun :
la parité avec son profil et trois passes réelles au SHA exact restent les tâches
1.2/1.3 de l'OpenSpec, conditionnées au contrat commun disponible et revu.
Un test local vert ne change jamais la réception matérielle NOT_RUN.

## Branche et publication

- Suivre [AGENTS.md](../../../AGENTS.md) (PR ouverte d'abord, rebase avant
  d'éditer, lot cohérent) et [docs/agent-pr-workflow.md](../../../docs/agent-pr-workflow.md).
- Jamais de commit sur `master`, jamais de contournement de hook, de merge
  ni de passage Ready par l'agent ; la PR reste Draft.
- Messages de commit au format Conventional Commits, comme l'historique.
- Corps de PR en français selon le gabarit du skill `pr` de nabla-openclaw
  (`workspaces/coder/skills/pr/SKILL.md` : Résumé, Preuves avant/après,
  Risque de fusion, Statuts). Il liste les commandes de réception à lancer
  sur la workstation pour tout ce qui est resté `NOT_RUN`.

## Interdits propres à ce dépôt

- Écrire une procédure ou un script qui modifie une clé (PIN, PUK, slots,
  applets, reset) sans demande explicite, et toujours en le signalant.
- Lancer une commande qui écrit sur une YubiKey, demande un PIN ou attend
  un toucher : c'est au propriétaire.
- Ajouter une clé privée, un numéro de série, une sauvegarde chiffrée ou un
  identifiant personnel dans un fichier, un test ou un message.
