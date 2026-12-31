# Tâches — Réception PT-01/R2

- [x] 1.1 [CODE] Étendre les tests hermétiques des politiques/profil avec fixtures FORMAT, DOC publique, CODE/test, RUNTIME_WAIT matériel, clé/PIN/coffre/agent ou HOME demandé ; contrôler le refus avant appel modèle et la gate `just test`, sans lancer une commande matérielle. Réutiliser les tests existants, pas de nouveau moteur.
  - Preuve locale (31/12) : `tests/test_agent_policy_contract.py::PassRoutingContract`, fixtures `tests/fixtures/pass-routing-pt01.json` ; reçus invalides refusés (appel modèle avant/après refus, mauvaise route/gate, fausse réception matérielle). Oracle synthétique uniquement : aucune exécution ni parité attestée du moteur commun.
- [ ] 1.2 Après disponibilité du contrat commun PT-01/R2, vérifier le profil existant et la parité type/file/reçu/gates SHA au moyen des fixtures ; promouvoir la part codable lorsque la dépendance est satisfaite.
- [ ] 1.3 Recevoir trois passes réelles du profil commun sur seules données synthétiques/publiques et gates natives au SHA exact, route et coûts attestés, absence de matériel, secret, second writer ou scheduler. Runtime NOT_RUN tant qu'inaccessible ; aucun ordre d'exécution ni retrait.
- [ ] 1.4 Enregistrer les preuves et limites, valider OpenSpec strict et les gates natives ; archiver seulement après réception indépendante et revue. La réception historique PT-01 du 11/12 n'est pas réouverte.

Recette matérielle : distincte et non demandée dans cette migration, NOT_RUN.
