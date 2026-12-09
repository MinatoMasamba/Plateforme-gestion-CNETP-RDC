# Plan de mission supervisée Codex

Lancement et essais : 23 novembre 2026. Consolidation : 25 novembre 2026. Directeur : agent principal Codex. Révision testée : e610a29d ; différentiel relu jusqu’à 5b5f18e7.

## Mandat et destination

Appliquer d’abord les migrations explicitement demandées, puis auditer sans correction applicative. Une autre session écrivait dans `audit_cne_itp_multiagents/` ; l’utilisateur l’a confirmé et a demandé une destination distincte. Seul ce dossier `audit_cne_itp_supervise_codex_20261123/` constitue le livrable final de cette mission. Les rapports 01–17 ont été révisés par le directeur après les investigations spécialisées et les conflits de fichiers ; les rapports 18–19 et transversaux ont été remis dans ce dossier.

## Équipe réellement exécutée

19 sous-agents spécialisés `audit01` à `audit19`, puis six sous-agents `transverse_a` à `transverse_f`. Maximum technique : trois sous-agents simultanés avec le directeur, soit quatre agents au total. Les missions suivantes ont démarré au fil des places libérées ; aucun groupe de cinq simultanés n’est revendiqué.

Les spécialistes ont enquêté séparément dans le code/documentation et rédigé leur rapport. Le directeur a centralisé les tests, construit les données fictives, exécuté les navigations, contre-vérifié les conclusions et arbitré la consolidation. Les résultats TESTÉ lui sont explicitement attribués. Aucun agent n’a été présenté comme ayant exécuté un test ou une navigation qu’il n’a pas réalisés.

## Méthode

Reconnaissance → cartographie de trois référentiels distincts → 19 perspectives professionnelles → six contrôles transversaux → contre-tests → déduplication et verdict personnel. Chaque rôle examine fonctions, interface, métier, technique, permissions et usage quotidien ; cas normal, incomplet, interdit, erreur plausible et retour. Les cas non exécutés restent NON TESTÉ.

Les trois référentiels sont les 19 sous-rôles historiques CTC, les 19 postes nominatifs ST v3 et les 24 postes du catalogue Phoenix. Aucune correspondance ni habilitation n’est déduite d’un nombre, d’un nom ou d’une structure.

## Sécurité et isolation

Sauvegarde cohérente avant les six migrations locales autorisées ; détail dans `06_PREUVES/LOGS_SANITISES/MIGRATIONS.md`. Les essais utilisent un schéma SQLite de test et des fichiers temporaires indépendants, identités fictives et notifications externes neutralisées. Aucune création de compte réel, aucun dossier officiel manipulé, aucun correctif de production, commit ou push dans cette mission. La seule écriture métier locale autorisée hors tests est l’application initiale des migrations.

## Statut final

19/19 missions spécialisées terminées ; 6/6 transversales terminées. Le directeur conserve 21 familles consolidées, dont certaines conditionnelles ou à arbitrer, et les faux positifs écartés. La mission documentaire est terminée ; les opérations non couvertes sont explicitement exclues du verdict. La plateforme n’est pas déclarée globalement prête.
