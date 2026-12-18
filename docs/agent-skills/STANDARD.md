# Standard Agent Skills et découverte multi-environnements

Référence : [agentskills.io](https://agentskills.io), [OpenCode Skills](https://opencode.ai/docs/skills/), [Claude Code Skills](https://code.claude.com/docs/en/skills).

## Principe

Un skill est un dossier contenant un `SKILL.md` avec un frontmatter YAML et des instructions Markdown. Le chargement est progressif :

1. **Catalogue** : seuls `name` et `description` sont exposés au démarrage.
2. **Activation** : le corps du `SKILL.md` est chargé quand la tâche correspond.
3. **Ressources** : `references/`, `scripts/`, `assets/` ne sont lus qu'à la demande.

Le référentiel canonique du projet est `.agents/skills/`. Aucun skill ne doit être dupliqué dans un autre dossier : les environnements qui ne lisent pas `.agents/skills/` reçoivent des liens symboliques générés par `scripts/setup_agent_skills.sh`.

## Frontmatter

Champs standard utiles :

```yaml
---
name: nom-du-dossier
description: Ce que fait le skill et quand l'utiliser.
license: MIT
compatibility: Django 6.0 / Flutter
metadata:
  source: github.com/owner/repo
  commit: abc123
  audit: 2026-12-16
---
```

Règles du projet :

- `name` et le dossier utilisent le même identifiant en `kebab-case` minuscule.
- `description` est obligatoire et décrit à la fois le rôle et le moment d'utilisation.
- `SKILL.md` reste sous 500 lignes pour les compétences CNE-ITP ; les détails vont dans `references/`. Un skill externe volumineux est accepté après audit et signalé en avertissement par `check_skills.py`.
- Les chemins sont relatifs à la racine du skill ou du dépôt.
- Pour Codex, un fichier `agents/openai.yaml` peut fournir le nom d'affichage et le prompt par défaut.

## Matrice de découverte

| Environnement | Emplacements projet | Emplacements globaux | Lit `.agents/skills/` ? |
|---|---|---|---|
| OpenCode | `.opencode/skills`, `.claude/skills`, `.agents/skills` | `~/.config/opencode/skills`, `~/.claude/skills`, `~/.agents/skills` | Oui |
| Claude Code | `.claude/skills/<skill>/SKILL.md` | `~/.claude/skills/<skill>/SKILL.md` | Non : liens par skill |
| Codex | `.agents/skills` | `~/.agents/skills` | Oui |
| Gemini CLI | `.gemini/skills`, `.agents/skills` | `~/.gemini/skills`, `~/.agents/skills` | Oui |
| Cursor | `.agents/skills`, `.cursor/skills` | `~/.agents/skills`, `~/.cursor/skills` | Oui |
| GitHub Copilot | `.github/skills`, `.claude/skills`, `.agents/skills` | `~/.copilot/skills`, `~/.claude/skills`, `~/.agents/skills` | Oui |
| DeepSeek via OpenCode/Codex | `.agents/skills` | `~/.agents/skills` | Oui |
| DeepSeek harness lisant `DEEPSEEK.md` | `.agents/skills` | `~/.agents/skills` | Oui |
| Deep Code officiel | `.deepcode/skills/<skill>/SKILL.md` | `~/.agents/skills` | Non : liens par skill |

## Précédence

- OpenCode enregistre `.claude/skills` avant `.agents/skills` ; en cas de doublon, `.agents/skills` gagne.
- Les skills projet priment sur les skills globaux.
- Un skill spécifique au projet (`cnetp-design`, compétences CNE-ITP) prime sur un skill générique.
- La sécurité, l'accessibilité et les règles métier ne sont jamais sacrifiées par un skill externe.
