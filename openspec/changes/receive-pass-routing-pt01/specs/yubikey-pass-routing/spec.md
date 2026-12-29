## ADDED Requirements

### Requirement: Routage hermétique et exclusion matérielle

Le profil SHALL fournir uniquement les faits et gates hors ligne au moteur commun et SHALL interdire tout accès à carte, USB, HOME, agent de clés, coffre ou secret dans la factory.

#### Scenario: Tâche matérielle ou secrète
- **WHEN** une tâche demande PIN, signature, déverrouillage, opération PIV/FIDO2 ou données de carte/clé réelles
- **THEN** elle reste RUNTIME_WAIT/NOT_RUN sans demande opérateur, sans appel modèle ni accès matériel ; un CODE hermétique indépendant peut être choisi.

#### Scenario: Format, documentation ou code hermétique
- **WHEN** une tâche autorisée concerne FORMAT, DOC publique, ou CODE/test synthétique
- **THEN** la porte commune sélectionne respectivement CPU, GPT-4.1 ou Astra sous OpenHands sans mutation de droits ni accès secret.

### Requirement: Parité de la gate et preuve de réception séparée

Le profil SHALL préserver le contrôle `just test`, la politique de sécurité et les preuves au SHA exact ; une réception matérielle SHALL rester séparée.

#### Scenario: Gate locale réussie et matériel absent
- **WHEN** les tests hermétiques passent au SHA candidat mais la preuve matérielle est absente
- **THEN** seule la preuve locale est TESTED, la recette reste NOT_RUN, aucune activation ni fusion n'est autorisée.

#### Scenario: Contrat ou preuve de parité absent
- **WHEN** le contrat commun manque, une gate échoue ou une régression de refus est observée
- **THEN** le profil historique reste en service, sans nouveau scheduler ni remplacement automatisé.
