# Recette — Assistant Neuronne dans la console d’administration

Date : 1er novembre 2026. Copie SQLite isolée `/tmp/console_neuronne.sqlite3` ; aucun envoi réel.

## Livré

- Bouton **« Neuronne admin »** dans la barre supérieure de `/dashboard/administration/`, visible sur toutes les pages de la console pour les comptes staff, avec le bouton flottant de l’assistant. Les comptes console non staff ne voient ni le bouton ni le widget.
- Nouveau contexte `admin` réservé aux comptes staff ayant l’accès console (`is_neuronne_admin`).
- Ce contexte expose **tous les outils enregistrés** de l’assistant, sans filtre de scope : administration des comptes et adhésions, nominations ST, gouvernance, normes/documents, organisation, messages, rapports. Les contrôles serveur et l’audit restent appliqués par chaque outil.
- Le panneau s’ouvre avec `data-scope="admin"` et crée une session `AgentSession(scope='admin')`.

## Vérifications

- `tests/test_neuronne_admin.py` : **12 réussis**, dont les nouveaux contrôles du scope admin (réservé aux administrateurs console, session API 201 pour l’admin et 403 pour un compte ordinaire, tous les outils exposés, bouton présent dans la console).
- `manage.py check`, `makemigrations --check --dry-run`, `ruff check .` : sans erreur. Migration `ia_agent.0013` appliquée.
- Recette Playwright desktop 1440 px, tablette 1024 px et mobile 390 px : bouton visible, panneau ouvert dans la fenêtre, aucun débordement horizontal, aucune erreur JavaScript, session admin créée.
- Preuves : `reports/console_neuronne/recette.json`, `recette.log`, `console_*.png`, `neuronne_*.png`.
- Script reproductible : `scripts/check_console_neuronne.py`.

## Limites

- Le test local désactive DeepSeek : la session et le panneau sont vérifiés, mais aucune réponse LLM n’est générée hors production.
- Les outils restent soumis aux permissions de leur service ; « tous les outils » ne signifie pas contournement des contrôles métier.
- Aucun compte réel n’a été créé, modifié, nommé ou contacté pendant la recette.
