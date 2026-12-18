# SECURITY_AUDIT.md — Réexamen sécurité

## 1. Périmètre

Réexamen des 35 avertissements de `check_skills.py`, des communications réseau, des hooks, des dépendances, des permissions et des exclusions Graphify. Aucune donnée métier n'a été modifiée ni aucune opération sensible exécutée.

## 2. Les 35 avertissements — analyse et verdict

### 2.1 Skills volumineux (> 500 lignes) — 3 avertissements

| Skill | Lignes | Verdict |
|---|---|---|
| `graphify` | 839 | Accepté — skill officiel, relu, `metadata.audit` présent |
| `emil-design-engineering` | 683 | Accepté — instructions uniquement, aucune instruction cachée |
| `dart-migrate-to-checks-package` | 532 | Accepté — skill officiel Dart, tables de correspondance |

Risque : chargement en contexte plus volumineux (coût de tokens). Mitigation : chargement progressif, le corps n'est lu qu'à l'activation.

### 2.2 `webapp-testing` — usage de `file://`

`examples/static_html_automation.py` ouvre un fichier HTML local de démonstration via `file://`. Verdict : **accepté comme exception externe** (cas légitime, aucun accès à un chemin sensible, fichier généré par l'exemple lui-même).

### 2.3 Scripts avec `subprocess` / `eval` — 31 avertissements

| Famille | Scripts | Rôle | Verdict |
|---|---|---|---|
| `docx` / `pptx` / `xlsx` | `office/soffice.py`, `accept_changes.py`, `thumbnail.py`, `recalc.py` | Lancement de LibreOffice et manipulation locale | Accepté — aucun envoi réseau |
| `webapp-testing` | `with_server.py` | Démarre un serveur local puis exécute une commande explicite (`shell=True`) | Accepté sous condition : uniquement des commandes maîtrisées |
| `ui-styling` | `shadcn_add.py`, `tailwind_config_gen.py` (+ tests) | Exécute `npx` dans le dossier du projet | Accepté sous condition : réseau seulement si l'utilisateur demande l'installation |
| `skill-creator` | `run_eval.py`, `run_loop.py`, `improve_description.py` | Évaluation de skills | Accepté — les `eval(` détectés sont des noms de fonction (`run_eval`), pas du `eval` dynamique |
| `design` / `design-system` / `brand` / `ui-ux-pro-max` | génération, validation, tests | Traitement local + génération de tokens | Accepté — les appels API sont isolés dans `design` |
| `humanizer` | `validate-package.py` | Validation locale du paquet | Accepté |

### 2.4 Aucun secret détecté

Le scan des secrets (`sk-`, `ghp_`, `AKIA`, clé privée) n'a rien trouvé. Aucune clé codée en dur : les clés Gemini/Atlas/MuAPI/UberLLM sont lues dans l'environnement (`GEMINI_API_KEY`, etc.).

## 3. Communications réseau — politique

Plusieurs skills peuvent initier des appels réseau :

| Skill / script | Destination | Déclencheur |
|---|---|---|
| `design/scripts/logo/generate.py` | `api.atlascloud.ai`, `api.muapi.ai`, `api.uberllm.dev` | Génération d'image, clé d'environnement requise |
| `design/scripts/cip/generate.py` | Gemini | Génération, `GEMINI_API_KEY` requise |
| `design-system/scripts/fetch-background.py` | `images.pexels.com` | Téléchargement d'images de fond |
| `ui-styling/scripts/shadcn_add.py` | registre npm via `npx` | Installation de composants shadcn |
| `impeccable/scripts/live-browser.js` | `localhost` uniquement | Prévisualisation locale |

**Décision de sécurité : interdire par défaut, autoriser individuellement.**

- Ces scripts ne s'exécutent jamais automatiquement : ils sont invoqués par l'agent quand la mission le demande.
- Les générateurs d'image (`design`) ne doivent tourner **qu'avec une clé dédiée et sans donnée métier** (aucun prompt, document ni donnée personnelle CNE-ITP ne doit être envoyé à un service externe).
- `ui-styling` n'installe rien sans demande explicite.
- `impeccable` reste en local.

## 4. Hooks

| Hook | Événement | Commande | Portée | Verdict |
|---|---|---|---|---|
| `.codex/hooks.json` | `PreToolUse` Bash | `graphify hook-check` | Lecture seule | Accepté — vérifié sans écriture ni exfiltration |

Aucun autre hook (`.claude/`, `.cursor/`, `.deepcode/`) n'est activé. Les liens symboliques ne portent aucun hook.

## 5. Exclusions Graphify

`.graphifyignore` exclut notamment : `.git/`, `mon_env/`, `node_modules/`, `media/`, `staticfiles/`, `.cache/`, `reports/`, `db.sqlite3`, `*.pdf`, `*.png`, `*.docx`, `vendor/`, `web/static/dist/`, `.phoenix_documents/`, `private/`, `.temporary_sc_*`, `external_redaction/`.

**Constats :**

- Les documents confidentiels (`.phoenix_documents/`, `private/`, `media/`, `db.sqlite3`) sont bien exclus. ✔
- **`.env` n'est PAS exclu.** Le graphe est généré en `--code-only` (les fichiers sans extension/shebang ne sont pas parsés), donc `.env` n'est pas indexé aujourd'hui, mais c'est une dépendance implicite fragile.

**Recommandation (P0)** : ajouter `.env` et `*.env` à `.graphifyignore` pour rendre la protection explicite et indépendante du mode d'extraction. **Corrigé le 2026-12-16** (`.env` et `*.env` ajoutés).

## 6. Risque d'injection de prompt

- Les `SKILL.md` externes proviennent de dépôts épinglés par commit ; aucune instruction contraire à `AGENTS.md` (ignorer les règles, exfiltrer, contourner les permissions) n'a été trouvée lors de la lecture ciblée.
- Les descriptions des 53 compétences CNE-ITP sont internes et maîtrisées.
- Risque résiduel : tout contenu externe non ré-audité lors d'une mise à jour. La procédure de mise à jour (`INSTALL.md`) impose un ré-audit avant `npx skills update`.

## 7. Conclusion

Aucun risque critique non traité. Deux actions de durcissement : (1) exclure `.env` de Graphify, (2) formaliser la politique « réseau interdit par défaut » pour les scripts de génération d'image.
