Lire les conventions du projet dans `AGENTS.md` depuis la racine.

- DeepSeek est utilisé via OpenCode/Codex : les compétences sont découvertes dans `.agents/skills/`.
- Catalogue : `docs/agent-skills/CATALOG.md`.
- Pour toute tâche UI/UX, appliquer `.agents/skills/cnetp-design/SKILL.md` et `DESIGN.md`.
- Charger uniquement les compétences utiles à la mission (divulgation progressive).
- Les compétences externes sont épinglées dans `skills-lock.json` ; leurs scripts et hooks sont audités (`docs/agent-skills/SECURITY.md`).
- Pour les questions d'architecture, interroger Graphify avant de relire tout le dépôt.
- Vérifier les changements sur ordinateur et mobile et préciser les limites observées.
