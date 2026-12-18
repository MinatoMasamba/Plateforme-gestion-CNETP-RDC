# MULTI_AGENT_COMPATIBILITY.md — Compatibilité réelle vs théorique

## Principe

La présence d'un fichier de configuration ne prouve pas que l'agent le lit. On distingue :

- **vérifié** : le chargement a été constaté dans un environnement réel ;
- **configuré** : les chemins/liens attendus par la documentation sont en place, mais non exécutés ici ;
- **non testé** : environnement indisponible dans cette session.

## État par environnement

| Environnement | Découverte attendue | État démontré |
|---|---|---|
| OpenCode (DeepSeek) | `.agents/skills/` | **vérifié** — `cnetp-design` chargé en session ; `check_skills.py` valide les 120 |
| DeepSeek via OpenCode/Codex | `.agents/skills/` | **vérifié** — même harness qu'OpenCode/Codex |
| Claude Code | `.claude/skills/<skill>` (liens) | **configuré** — 120 liens vérifiés, non exécuté |
| Codex | `.agents/skills/` + `.codex/config.toml` | **configuré** — hook vérifié, non exécuté |
| Gemini CLI | `.agents/skills/` (selon doc) | **configuré** — non exécuté |
| Cursor | `.cursor/rules/` + `.agents/skills/` | **configuré** — règle `cnetp-design.mdc` présente, non exécuté |
| GitHub Copilot | `.agents/skills/` + `.github/copilot-instructions.md` | **configuré** — non exécuté |
| Deep Code officiel | `.deepcode/skills/<skill>` (liens) | **configuré** — 120 liens vérifiés, non exécuté |

## Vérifications effectuées ici

- OpenCode : session courante avec `cnetp-design` découvert (preuve dans le contexte d'exécution).
- Liens : `scripts/setup_agent_skills.sh --check` → **240 liens vérifiés** (120 Claude + 120 Deep Code), cibles correctes.
- Lockfile : `npx skills install --dry-run` reconstruit les 65 entrées épinglées.
- Pointeurs : `CLAUDE.md`, `GEMINI.md`, `DEEPSEEK.md`, `.github/copilot-instructions.md`, `.cursor/rules/cnetp-design.mdc` présents et cohérents.

## Ce qui n'est PAS démontré

- Le chargement effectif dans Claude Code, Codex, Gemini CLI, Cursor et GitHub Copilot (aucun de ces binaires n'a été lancé sur ce poste).
- Le chargement des **120** skills (seul `cnetp-design` a été observé chargé dans OpenCode ; les autres sont présents et valides mais non activés en session).
- La découverte sur les emplacements **globaux** (`~/.agents/skills`, `~/.claude/skills`).

## Plan de validation réelle (hors cette session)

1. Lancer chaque CLI sur un poste dédié et vérifier la liste des skills détectés.
2. Activer au moins une skill par environnement (ex. `@cnetp-design` sous Claude Code, `/graphify` sous Codex) et consigner la sortie.
3. Consigner « non testé » pour tout environnement indisponible plutôt que de déclarer une compatibilité non vérifiée.

## Conclusion

Compatibilité **partiellement vérifiée** : OpenCode/DeepSeek et la mécanique de liens sont réels ; les autres environnements sont **configurés** mais non exécutés. Aucune déclaration de compatibilité complète n'est faite sur la seule présence des fichiers.
