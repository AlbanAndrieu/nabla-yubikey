# Conception — Profil YubiKey et routage des passes

Référence : [OpenClaw PT-01/R2](https://github.com/AlbanAndrieu/nabla-openclaw/blob/master/openspec/changes/complete-factory-pass-triage/design.md). OpenClaw possède sélection, files, modèle et trace ; Compose possède LiteLLM et l'infrastructure ; YubiKey fournit uniquement les faits et gates hermétiques du projet. Ne pas créer de CLI, cron ou skill global parallèle.

Le profil `nabla-yubikey` déjà reçu est l'oracle local. FORMAT = outil natif sans LLM ; DOC = documentation technique publique autorisée sur GPT-4.1 ; CODE = code/test hermétique sur Astra sous OpenHands. Une opération nécessitant une YubiKey, une touche, un PIN/PUK, un GPG/SSH agent, PC/SC, USB, PIV, FIDO2, Vaultwarden, KeePassXC, des clés, un fichier privé ou le HOME réel reste RUNTIME_WAIT/NOT_RUN. Pas de passthrough, accès live, copie de secret, changement de PIN/slots, signature ou déverrouillage demandé à l'opérateur. Les tests emploient uniquement des fixtures synthétiques et doubles d'outils ; pas de données de carte, clé privée réelle, accès réseau ou sudo.

L'admission puis la gate `just test` et les tests des politiques restent au SHA exact ; un PASS hermétique ne prouve ni présence ni réception matérielle. Après preuve de parité du nouveau contrat, réutiliser le profil commun, pas de retrait prématuré, aucune nouvelle planification locale. Publication Draft uniquement, reçus expurgés, runtime NOT_RUN si inaccessible.

Dépendance : disponibilité du contrat commun PT-01/R2 revu. Les fixtures indépendantes peuvent progresser avant ; les tâches d'intégration et de recette ne deviennent éligibles qu'après preuve de la dépendance. Le rollback conserve l'unique profil validé historiquement.
