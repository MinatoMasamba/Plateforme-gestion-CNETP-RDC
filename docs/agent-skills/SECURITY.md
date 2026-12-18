# Audit et sécurité des compétences

Toute compétence externe est épinglée sur un commit précis avant installation. Les scripts et hooks sont autorisés uniquement après revue documentée dans ce fichier et dans `CATALOG.md`.

## Checklist par skill

- [ ] Source vérifiée : dépôt officiel ou auteur identifié, licence lisible.
- [ ] Commit épinglé dans `skills-lock.json` et `CATALOG.md`.
- [ ] `SKILL.md` : frontmatter valide, `name` = dossier, `description` présente, moins de 500 lignes pour les skills CNE-ITP. Les skills externes volumineux sont signalés en avertissement et relus.
- [ ] Aucune instruction cachée contraire à `AGENTS.md` (ignorer les règles, exfiltrer, contourner les permissions).
- [ ] Scripts : lecture ciblée ; pas de téléchargement/exécution distante (`curl | sh`, `wget | bash`), pas de suppression destructive, pas de modification hors du dépôt.
- [ ] Réseau : aucune requête non déclarée, aucune télémétrie, aucun envoi de code privé ou de `.env`.
- [ ] Secrets : aucun jeton, clé, mot de passe, cookie ou donnée personnelle.
- [ ] Hooks : événements déclenchés, commandes exécutées, portée, possibilité de désactivation.
- [ ] Décision : `accepté`, `instructions seules` ou `rejeté`.

## Motifs interdits dans les skills

`check_skills.py` signale notamment :

- secrets probables (`sk-`, `ghp_`, `AKIA`, clé privée) ;
- `curl ... | sh`, `wget ... | bash`, `eval(` ;
- chemins absolus personnels (`/home/...`, `C:\Users\...`) ;
- liens markdown vers `file://` ou hors dépôt ;
- `node_modules` dans les skills.

Les motifs interdits sont bloquants pour les skills CNE-ITP. Pour les skills externes audités, ils sont remontés en avertissement et doivent être justifiés ci-dessous.

## Scripts et hooks

- Les scripts doivent être relus avant la première exécution.
- Un hook qui modifie `AGENTS.md` ou d'autres fichiers partagés doit être inspecté et son diff validé.
- Un skill dont le script échoue à l'audit est conservé en mode instructions seules : le script est retiré et l'exception est notée.
- Ne jamais exécuter un script de skill avec des identifiants de production ou des données réelles.
- `DISABLE_TELEMETRY=1` est utilisé pour le CLI `skills`.

## Vérifications automatiques

```bash
python scripts/check_skills.py
./mon_env/bin/python -m pytest -q
ruff check .
```

La CI exécute `python scripts/check_skills.py` après `ruff`.

## Audit du 2026-12-16

### Sources externes acceptées

| Source | Commit | Licence | Décision | Notes |
|---|---|---|---|---|
| `DietrichGebert/ponytail` | `c01848810e995f356b91dfcf5d1d24fa8c5dda67` | MIT | accepté, instructions seules | Aucun script. |
| `obra/superpowers` | `522986dabe61efd8bee711a6ffe30df679cf6195` | MIT | accepté | Skills d'ingénierie ; scripts `task-start`, `task-done`, `sdd-*`, `review-package` locaux. |
| `anthropics/skills` | `c82f95bc9d46711013adb11f692bcd915f559ce0` | Apache-2.0 | accepté | 13 skills ; scripts `docx`/`pdf`/`pptx`/`xlsx` de manipulation de documents, `webapp-testing` local, `skill-creator` d'évaluation. |
| `nextlevelbuilder/ui-ux-pro-max-skill` | `4c3e245ba35b05be63768977a7e185acb95d77d4` | MIT | accepté | Scripts locaux de recherche et de génération de tokens ; appels API externes uniquement dans `design` avec clés d'environnement. |
| `pbakaus/impeccable` | `637e3adaa1adc72a38bbb80c82e1f200f239ceec` | Apache-2.0 | accepté | Scripts locaux et serveur de prévisualisation sur `localhost` ; aucune télémétrie observée. |
| `emilkowalski/skills` | `8660acef2380863cd8a6f40febd208e4f396d0d2` | MIT | accepté, instructions seules | Skill `emil-design-eng` renommé `emil-design-engineering`. |
| `vercel-labs/agent-skills` | `18e8440f8e9eebe072fe1617bf19af957e942a97` | MIT | accepté, instructions seules | Skill `web-design-guidelines`. |
| `blader/humanizer` | `a7d8ee075f06e624024beac0d4485b179a5e16ab` | MIT | accepté | Script de validation local ; doublon imbriqué retiré. |
| `flutter/agent-plugins` | `0ffe36981289c0c551426036efe4b0c72cd8717d` | BSD-3-Clause | accepté, instructions seules | 10 skills Flutter ; les skills Dart sont pris dans `dart-lang/skills`. |
| `dart-lang/skills` | `f8b0bb938461e87c0fd0bd440f9777b7febc6c76` | BSD-3-Clause | accepté, instructions seules | 15 skills Dart. |
| `Graphify-Labs/graphify` | `27692ddcecec0e183315329e8f418a7c1ff62244` | Apache-2.0 | accepté | Installation via `uv` ; hook Codex `graphify hook-check` sans écriture. |

### Points de vigilance vérifiés

- `webapp-testing/examples/static_html_automation.py` utilise `file://` uniquement pour ouvrir un fichier HTML local de démonstration ; accepté comme exception externe.
- `webapp-testing/scripts/with_server.py` lance une commande fournie explicitement avec `shell=True` ; à n'utiliser qu'avec des commandes maîtrisées.
- `ui-styling/scripts/shadcn_add.py` exécute `npx` dans le dossier du projet ; pas d'accès réseau implicite hors installation demandée.
- `design/scripts/**/generate.py` peut appeler Gemini, Atlas Cloud, MuAPI ou UberLLM avec des clés lues dans l'environnement ; aucune clé n'est codée en dur. Ne pas lancer sans clé dédiée et sans données sensibles.
- `design-system/scripts/fetch-background.py` télécharge des images Pexels déclarées ; aucune donnée locale n'est envoyée.
- `impeccable/scripts/live-browser.js` communique avec un serveur local sur `localhost` et un jeton de session ; aucune destination distante observée.
- `docx`/`pptx`/`xlsx` : scripts de conversion et validation locaux, avec `subprocess` pour LibreOffice ; aucun envoi réseau.
- `skill-creator` : les occurrences de `eval(` détectées sont des noms de fonction (`run_eval`) ; aucun `eval` dynamique.
- Les dépendances Python ou Node nécessaires aux scripts ne sont pas installées automatiquement par les skills ; les installer dans un environnement dédié si un script est utilisé.
