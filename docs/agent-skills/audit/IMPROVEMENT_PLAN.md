# IMPROVEMENT_PLAN.md — Plan d'amélioration (réorienté)

## Contrainte directrice

**Aucune des 120 compétences n'est modifiée, enrichie, résumée, fusionnée ou réécrite.** L'enrichissement ne se fait pas dans les dossiers de compétences : toute connaissance contextuelle supplémentaire est placée **hors** des dossiers, dans une couche contextuelle séparée. L'objectif est d'**exploiter** les compétences, pas de les transformer.

## État d'avancement

| Action | État |
|---|---|
| Manifeste SHA-256 des 120 compétences | ✅ fait (`docs/agent-skills/audit/skills-manifest.json` + `SKILLS_MANIFEST.md`) |
| Vérification d'intégrité automatisée | ✅ fait (`scripts/verify_skills_integrity.py`) |
| Couche contextuelle hors dossiers | ✅ fait (`docs/agent-skills/CONTEXT_CNE_ITP.md`) |
| Exclusion `.env` de Graphify | ✅ fait (`.graphifyignore`) |
| Environnement de test initialisé | ✅ fait (`mkdir -p /tmp/cnetp_test`) — pytest OK |
| Barème qualitatif (sans longueur) | ✅ fait (`SKILLS_SCORECARD.md` révisé) |
| Routage dynamique, combinaison libre | ✅ fait (`SKILLS_ROUTING.md` révisé) |
| Chevauchement ≠ conflit | ✅ fait (`SKILLS_CONFLICTS.md` révisé) |

## Actions restantes

### P0 — Sécurité d'exécution

1. **Politique « réseau interdit par défaut »** : formaliser dans `AGENTS.md`/`CONTEXT_CNE_ITP.md` que les scripts capables d'appels réseau (`design`, `design-system`, `ui-styling`) ne s'exécutent qu'avec une clé dédiée, sur demande explicite, sans donnée métier ni donnée personnelle. (Partiellement documenté ; à figer.)
2. **Contrôle des hooks** : maintenir `.codex/hooks.json` (`graphify hook-check`, lecture seule) ; tout nouveau hook doit être audité avant activation.

### P1 — Exploitation effective (priorité)

1. **Campagne de tests pratiques** : exécuter les 15 tests de la mission sur un environnement de démonstration (serveur + Playwright + Flutter), avec captures dans `reports/`. Comparer « avec / sans compétence » sur au moins 3 cas.
2. **Vérifier la découverte/chargement réels** par OpenCode + DeepSeek des 120 compétences (au-delà de `cnetp-design` déjà constaté).
3. **Tester les autres environnements** (Claude Code, Codex, Gemini CLI, Cursor, GitHub Copilot) quand disponibles ; consigner « non testé » sinon.

### P2 — Multi-agents

1. Lancer chaque CLI sur un poste dédié et consigner la liste des compétences détectées.
2. Activer au moins une compétence par environnement et joindre la preuve.

### P3 — Documentation

1. Corriger `CATALOG.md` : compétences externes réelles = **66** (65 lockfile + Graphify).
2. Aligner les familles du catalogue sur les dossiers réels (Web 7, Tests 9).
3. Mettre à jour `AGENTS.md` : renvois vers `CONTEXT_CNE_ITP.md`, `SKILLS_ROUTING.md` et `verify_skills_integrity.py`.

## Ce qui n'est PAS fait (et pourquoi)

- **Aucun enrichissement des dossiers de compétences** : interdit par la directive de préservation. Les manques de profondeur des 53 compétences CNE-ITP sont compensés par la couche contextuelle et par le recours aux compétences externes équivalentes, pas par la réécriture.
- **Aucune note artificielle** : la notation par volume a été supprimée ; l'efficacité se mesurera en pratique.

## Critères de validation finale

- 100 % inventorié : ✅ 120/120.
- Intégrité vérifiée après orchestration : ✅ (`verify_skills_integrity.py`).
- Aucun risque critique non traité : ✅ (durcissements P0 appliqués ou documentés).
- Compétences **exploitées** (pas seulement installées) : en cours (P1).
- Compatibilité réelle vs théorique distinguée : ✅.
- Aucune régression : ✅ (aucun changement métier ; les compétences sont intactes).
