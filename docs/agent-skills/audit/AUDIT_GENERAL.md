# AUDIT_GENERAL.md — Audit et qualification des 120 Agent Skills

## 1. Objet

Auditer la bibliothèque de compétences partagée CNE-ITP : qualité réelle, sécurité, applicabilité au projet et compatibilité multi-agents. Ne pas considérer la présence d'un `SKILL.md` comme une preuve de compétence opérationnelle.

## 2. Méthode

- **Inventaire réel** : lecture des 120 dossiers `.agents/skills/<skill>/SKILL.md`.
- **Réconciliation** avec `docs/agent-skills/CATALOG.md` et `skills-lock.json`.
- **Métriques reproductibles** par skill : frontmatter, description, métadonnées, structure, volume de mots, exemples de code, ressources annexes.
- **Notation** : barème documenté dans `SKILLS_SCORECARD.md`.
- **Sécurité** : réexamen des 35 avertissements de `check_skills.py`, des communications réseau, des hooks et des exclusions Graphify.
- **Tests pratiques** : exécutés quand l'environnement le permet ; les cas non exécutés sont signalés, jamais fabriqués.

## 3. Chiffres réconciliés

| Indicateur | Valeur |
|---|---|
| Dossiers de compétences (`SKILL.md`) | **120** |
| Compétences externes | **66** |
| └ épinglées dans `skills-lock.json` | 65 |
| └ Graphify (hors lockfile, installé via `uv`) | 1 |
| Compétences CNE-ITP | **54** |
| └ créées le 2026-12-16 | 53 |
| └ `cnetp-design` (préexistante) | 1 |
| Entrées du catalogue (84 compétences) | 84 |
| Liens symboliques (Claude Code + Deep Code) | 240 |
| Erreurs `check_skills.py` | 0 |
| Avertissements `check_skills.py` | 35 |

### Réconciliation catalogue vs fichiers

Le catalogue compte **84 domaines**, le dépôt contient **120 skills**. L'écart s'explique par :

- Des domaines du catalogue sont **mappés** sur plusieurs skills externes (ex. `flutter-navigation` → `flutter-setup-declarative-routing` ; `dart-language` → 15 skills `dart-*`).
- Des collections externes installées ne sont pas des entrées du catalogue (ex. les 15 skills `obra/superpowers`, les 15 `dart-lang/skills`, les 7 `ui-ux-pro-max-skill`, les 13 `anthropics/skills`).
- Le catalogue compte « 65 externes » ; la réalité est **66** (Graphify est externe mais hors lockfile).

Le détail est dans `CATALOG.md` (« Skills externes installées ») et dans `SKILLS_SCORECARD.md`.

## 4. Verdict global (mis à jour selon la directive finale)

- **Conformité et sécurité : bon.** 0 erreur de validation, toutes les skills ont `name`/`description`/métadonnées/audit, aucune duplication de dossier, aucun secret détecté.
- **Notation révisée :** la notation par volume est **abandonnée** (la longueur d'un `SKILL.md` n'est pas une mesure de qualité). L'évaluation est désormais qualitative : pertinence, précision, efficacité, complémentarité, ressources, sécurité (`SKILLS_SCORECARD.md`).
- **Préservation :** aucune des 120 compétences n'a été modifiée, enrichie, résumée ni réécrite. La couche contextuelle est portée par `docs/agent-skills/CONTEXT_CNE_ITP.md` (hors dossiers de compétences).
- **Exploitation effective :** en cours. 5 compétences ont produit un résultat constaté (Graphify, `skill-creator`, `humanizer`, `check_skills`, `verify_skills_integrity`) ; les 115 autres sont « à valider en pratique ».
- **Multi-compatibilité : partiellement vérifiée.** OpenCode (chargement réel constaté) et les liens Claude/Deep Code sont vérifiés ; Claude Code, Codex, Gemini CLI, Cursor et GitHub Copilot n'ont pas été exécutés ici.

## 5. Livrables

| Fichier | Contenu |
|---|---|
| `SKILLS_SCORECARD.md` | Évaluation qualitative (méthode révisée) |
| `CUSTOM_SKILLS_AUDIT.md` | Diagnostic des 54 skills CNE-ITP |
| `SECURITY_AUDIT.md` | Réexamen des 35 avertissements, réseau, hooks, Graphify |
| `MULTI_AGENT_COMPATIBILITY.md` | Compatibilité vérifiée vs théorique |
| `PRACTICAL_TEST_RESULTS.md` | Résultats des tests pratiques |
| `SKILLS_CONFLICTS.md` | Chevauchements → complémentarités |
| `SKILLS_ROUTING.md` | Routage dynamique, combinaison libre |
| `IMPROVEMENT_PLAN.md` | Plan réorienté (exploitation, pas réécriture) |
| `SKILLS_MANIFEST.md` + `skills-manifest.json` | Manifeste SHA-256 des 120 compétences |
| `../CONTEXT_CNE_ITP.md` | Couche contextuelle hors dossiers |
| `../../scripts/verify_skills_integrity.py` | Vérification d'intégrité |

## 6. Limites

- L'efficacité réelle de la plupart des compétences n'est pas encore démontrée (campagne de tests pratiques en cours).
- Les environnements absents (Claude Code, Codex, Gemini CLI, Cursor, GitHub Copilot, appareil Flutter natif) sont déclarés « non testés », jamais « compatibles » sur la seule présence de fichiers.
