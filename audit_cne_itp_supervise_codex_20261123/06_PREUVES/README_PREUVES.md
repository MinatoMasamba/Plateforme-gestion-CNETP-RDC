# Registre et limites des preuves

Essais du 23/11/2026 sur e610a29d ; consolidation 25/11. Aucun essai de production. Les fichiersXML/JSON sont les sorties conservées des campagnes achevées, pas une nouvelle exécution du 25/11. Les noms d’hôtes ont été retirés desXML ; aucune session/cookie/mot de passe n’est conservé dans le livrable.

## Inventaire des campagnes

| Fichier | Résultat conservé |
|---|---|
|suite_ciblee.xml et.log|139 réussites,1échecPV sur140|
|suite_transversale.xml et.log|55 réussites,3 échecs de harnais sur58 ;1désélection hors total|
|contre_verifications.log + sondes_audit.py|10 sondes réussies ; première sondeGED réemploie le fichier source|
|contre_verifications_complement.xml/.log + sondes_complementaires.py|5 sondes réussies|
|contre_verifications_ged.xml/.log + sondes_ged.py|2 sondes réussies|
|dossier_pedagogique.xml|1sonde réussie avec trois sources distinctes et deux pièces VOTE|
|ui.xml + ui_19_roles.json/.log + parcours_ui.py|1 test réussi,19 profils legacy desktop/mobile|
|ui_focus.xml + ui_focus.json|1 test réussi,7vues ST et1casACGT ; modes/clics explicités dansJSON|

Total218cas exécutés :214 réussites,4 échecs. Un passage de sonde n’est pas une validation de conformité : plusieurs assertions attendent précisément le comportement problématique. Aucun « taux de disponibilité » ne peut être calculé à partir de ce ratio.

## Isolation appliquée lors des essais

Paramètres dérivés de config.settings_test, baseSQLite de test en mémoire et fichiers sous /tmp/cne_itp_audit_runtime ou tmp_path. BASE_DIR et MEDIA_ROOT pointaient vers une destination indépendante ; logs neutralisés, mail en mémoire, FCM/Twilio/LLM/Drive désactivés. Un garde réseau refusait les connexions sortantes pour les sondes ; le navigateur ne recevait que les URL du serveurlocal de test et les statiquesdu dépôt. LesCDNexternes étaient bloqués. Le code applicatif n’était pas modifié.

Commande de principe utilisée : `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 ... python -m pytest -p django -p audit_safety --ds=cne_audit_settings --nomigrations ...`. Le garde et les paramètres étaient temporaires. Les fichiers temporaires de harnais ne sont plus tous présents à la reprise du 25/11 : lesXML/JSON conservés restent les preuves d’exécution, et une reproduction doit reconstruire cet isolement avant de lancer une sonde. Ne pas relancer ces scripts avec les paramètres de la base locale réelle.

L’exclusion des migrations de données explique le seedactivity absent ; BASE_DIRisolé explique les deux assetscommuniqué manquants. Ce sont des limitesduharnais, pas trois anomalies métier. L’échecPV404/400 est analysé séparément. Les premières tentatives interrompues sont exclues du total ; les67captures proviennent des campagnes achevées authentifiées.

## Portée des captures

Desktop1440×1000, mobile390×844. Les septfocusST sont passés en mode sombre avant leur capturemobile ; les19accueilslegacy sont clairs. Capturer un état ne prouve pas la persistance d’une décision. Le scénarioACGT ouvre un projet sans version de lecture disponible : on a observé son chemin sans commande de décision, pas effectué une expertise normative complète.

Les agrégatslocaux sont des comptageslectureseuledu 23/11 ; aucune identité réelle ni droit individuel n’y est certifié. MIGRATIONS.md décrit l’opération préalable explicitement autorisée, distincte des essais isolés.
