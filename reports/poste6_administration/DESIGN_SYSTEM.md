# Design system administratif CNE-ITP

Stack conservée : templates Django, CSS partagé, Tailwind local, JavaScript et icônes Lucide locales. Vérification par Playwright. Aucun usage de Figma, Penpot, v0, Uizard, Framer, Mobbin ou Storybook n’est revendiqué ; aucun framework React ajouté.

## Composants réutilisables

- `rx-hero` : en-tête institutionnel, mission et action principale.
- `rx-metric` : indicateur calculé, périmètre explicite et état vide à zéro.
- `rx-admin-tabs` : réception, demandes, PV, registre et activité, limités au poste.
- `rx-admin-form` : identification, vote, pièces et vérification ; brouillon distinct de l’enregistrement.
- `rx-admin-message` : résultat confirmé par le serveur, erreur persistante et accessible via `role=status`.
- `rx-admin-record` : référence, état, documents privés, accusé et historique.
- `rx-activity-chart` : réceptions et demandes personnelles par jour, sans données fictives.

Palette : bleu institutionnel `#0095c9`, jaune `#fff24b`, rouge `#db3832` pour alertes ; texte foncé, bordures fines, surfaces légèrement translucides. Animations d’apparition et de survol limitées ; `prefers-reduced-motion` respecté. Les états restent exprimés en texte. Les champs et boutons sont dimensionnés pour le tactile.

Référence visuelle : spécification fournie par l’utilisateur. Le lien de partage ChatGPT n’a pas été récupéré par l’outil web ; aucune comparaison avec son contenu non accessible n’est revendiquée.

Les exemples REC-026, statistiques 6/4/3/12 et données de maquette ne sont pas injectés comme données de production.

Les dossiers Phoenix gardent leur moteur et leurs droits. La nouvelle réception administrative travaille sur les transmissions historiques existantes ; la création d’un projet neuf sans rattachement autorisé n’est pas simulée.
