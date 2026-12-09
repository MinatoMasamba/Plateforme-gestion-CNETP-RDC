# 04 — Corrections des régressions

## A. Profil expert

**Cause :** présence simultanée de groupes adoptés et historiques; champs groupe requis de manière contradictoire.
**Correction :** validation exige exactement une cible de groupe applicable au circuit sélectionné.
**Résultat :** `test_expert_can_classify_existing_group` passe.

## B. Isolation des versions

**Cause :** `current_organisation_version()` sélectionnait une version nouvellement proposée.
**Correction :**

- priorité à une version `ACTIVE` ;
- sinon conservation de la plus ancienne version proposée/validée déjà préparée ;
- aucune version nouvellement créée ne devient active implicitement.

**Résultat :** `test_president_management_does_not_allow_cross_version_edits_or_suspended_profiles` passe.

## C. Supervision CTM

**Cause :** route ancienne rendue inaccessible par une redirection globale.
**Correction :** restauration de la vue CTM détaillée et du contexte supervision, sans retirer les contrôles Pilotage.
**Résultat :** `test_ctm_graphs_and_journal_are_scoped` passe.

## Résidus de suite

- `/phoenix/` sans organisation configurée : attente de test historique à arbitrer ;
- deux tests Norme utilisent une commande `migrate` alors que le lanceur est en `--no-migrations` ;
- un test Playwright dépasse le délai dans l’environnement.

Ces cas ne concernent pas les trois régressions prioritaires.
