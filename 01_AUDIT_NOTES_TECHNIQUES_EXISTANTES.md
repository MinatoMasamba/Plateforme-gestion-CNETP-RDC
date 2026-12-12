# Audit du socle des notes techniques

Audit du dépôt local au 12 décembre 2026. Il ne décrit aucun déploiement.

- `NormeTechnicalNote` lie déjà une note à une norme, une version, un expert, une clause, une résolution et une révision optimiste. Le modèle refuse les changements ordinaires du contenu déposé.
- `NormeEditorialActions` expose `technical-notes`, `review` et `editorial-status`. Les droits sont calculés par `editorial_capabilities` selon le circuit LEGACY, le groupe et les affectations actives.
- `NormVersionHistory` charge les versions par l’API existante, rend le HTML strict retourné par l’API et permet lecture/comparaison/restauration. `CnetpRichText` équipe l’éditeur courant.
- `Notification` accepte le type `TECHNICAL_NOTE` dans le schéma du dépôt. Les notes peuvent désormais cibler le secrétaire désigné et l’action ouvrir une note précise.
- L’ancienne interface de notes était incluse sous l’éditeur ; elle ne présentait pas l’ensemble de la norme dans un panneau indépendant.
- INEA demeure une fonction backend optionnelle. Aucun contrôle INEA n’est exposé dans ce nouvel écran.

Vérifications réalisées : `manage.py check` et `makemigrations --check --dry-run` passent. Les résultats de tests et de capture sont consignés dans `07_RAPPORT_IMPLEMENTATION_NOTES_TECHNIQUES.md` après recette.
