# Installation et maintenance des compétences

## Architecture

- Référentiel canonique : `.agents/skills/<skill>/SKILL.md`.
- Catalogue des 84 compétences : `docs/agent-skills/CATALOG.md` (53 créées CNE-ITP, 22 installées, 8 mappées, 1 standard).
- Versions externes : `skills-lock.json` (65 skills externes épinglées).
- Liens Claude Code et Deep Code : `scripts/setup_agent_skills.sh`.
- Validation : `scripts/check_skills.py`.

## Prérequis

- Node.js >= 22.20 et `npx` (installé : Node 24.18).
- Python 3.12 avec PyYAML (`mon_env`).
- `uv` pour Graphify.
- Chrome pour les tests navigateur.

## Installation d'un skill externe

Toujours lister puis épingler un commit :

```bash
export DISABLE_TELEMETRY=1
npx -y skills@1.11.0 add <owner/repo>@<commit> --list
npx -y skills@1.11.0 add <owner/repo>@<commit> --skill <nom> -a codex -y --no-gitignore --no-telemetry
```

Pour plusieurs skills, répéter `--skill` (le séparateur par virgules n'est pas accepté par le CLI 1.11.0) :

```bash
npx -y skills@1.11.0 add <owner/repo>@<commit> \
  -s nom-un -s nom-deux -a codex -y --no-gitignore --no-telemetry
```

Vérifier que la copie canonique arrive dans `.agents/skills/`. Si le CLI écrit ailleurs, normaliser vers `.agents/skills/` puis supprimer les doublons. Le CLI peut installer un dépôt dont le `SKILL.md` est à la racine avec des fichiers annexes ; retirer les doublons imbriqués de `SKILL.md` et consigner l'audit.

Après installation :

```bash
./scripts/setup_agent_skills.sh
python scripts/check_skills.py
```

Mettre à jour `CATALOG.md` (source, commit, licence, audit) et `skills-lock.json`.

## Restauration et vérification

```bash
npx -y skills@1.11.0 install --dry-run --no-telemetry
npx -y skills@1.11.0 install -a codex --no-telemetry
```

La restauration utilise `skills-lock.json` et les commits épinglés. En CI, utiliser `--frozen-lockfile` pour interdire toute modification du lockfile.

## Liens multi-environnements

```bash
./scripts/setup_agent_skills.sh          # crée/rafraîchit les liens
./scripts/setup_agent_skills.sh --check  # vérifie sans modifier
```

Les liens sont créés par skill :

```text
.claude/skills/<skill>   -> ../../.agents/skills/<skill>
.deepcode/skills/<skill> -> ../../.agents/skills/<skill>
```

OpenCode, Codex, Gemini CLI, Cursor et GitHub Copilot lisent `.agents/skills/` directement. Claude Code et Deep Code officiel nécessitent les liens.

## Graphify

```bash
uv tool install graphifyy
graphify install --project --platform codex
graphify install --project --platform agents
graphify extract . --code-only --no-cluster
graphify cluster-only . --no-label --no-viz
```

Inspecter les fichiers générés et les hooks avant de les conserver. `graphify-out/` n'est pas versionné. Interroger le graphe avec `graphify query "..."` avant de relire de gros fichiers. Après une modification de code, lancer `graphify update .`.

## Changer de modèle IA

Dans OpenCode, changer de modèle (DeepSeek, Claude, GPT, Gemini) ne demande aucune réinstallation : le modèle change, le harness reste OpenCode et découvre le même `.agents/skills/`. Vérifier après changement que `cnetp-design` apparaît toujours et se charge via `@cnetp-design`.

## Mise à jour et rollback

- Mettre à jour un skill : ré-auditer, changer le commit dans `skills-lock.json` et `CATALOG.md`, relancer `npx skills install` ou `npx skills update <skill>`, puis `setup_agent_skills.sh` et `check_skills.py`.
- Rollback : restaurer le commit précédent et les fichiers de `.agents/skills/<skill>/`.
- Ne jamais installer une mise à jour sans audit de ses scripts ou hooks.

## Ajouter une compétence CNE-ITP

1. Créer `.agents/skills/<nom>/SKILL.md` avec frontmatter et `metadata` (`source: cnetp`).
2. Ajouter `references/` ou `scripts/` uniquement si nécessaire.
3. Renseigner l'entrée dans `CATALOG.md`.
4. Lancer `./scripts/setup_agent_skills.sh`.
5. Lancer `python scripts/check_skills.py`.
6. Tester sur une tâche réelle et consigner la preuve.
