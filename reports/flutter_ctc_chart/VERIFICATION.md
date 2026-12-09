# Graphique d’activité des sept sous-commissions

- Source : API GED existante `sc_activity`; aucune modification de données ou du périmètre métier.
- Compte : vote daté, transmission/réception au CTC et réception du rapport SC. Les dossiers affichés dans les résumés ne sont pas ajoutés une seconde fois à la série. Les connexions, contributions et révisions éditoriales ne sont pas incluses par cette API.
- Courbes cubiques bornées entre les échantillons, points et remplissage dégradé à faible opacité.
- Animation de présentation de 1,5 seconde avec décélération, désactivée si le système demande de réduire les animations.
- Légende : masquage/réaffichage; lien distinct vers les dossiers de la SC.
- Infobulles : période exacte du regroupement, SC et nombre réel d’actions; disponibles au survol et au toucher.
- Filtre de période existant conservé et relié à l’API.

Validation automatisée : 10 tests GED réussis, puis test ciblé d’infobulle réussi. Analyse Dart des deux fichiers : aucune erreur. Rendu lissé et légende vérifiés sur ordinateur et mobile (390 px).

## Bouton de menu HTML / Flutter

- Hamburger dans l’en-tête uniquement sous 768 px, comme `md:hidden` en HTML.
- Bouton latéral de 28 px, pictogramme Lucide `panel-left-close` de 16 px, padding 16 px.
- Réduction en rail de 68 px pour les postes 10/11 et réouverture conservées.
- Outils secondaires : masqués sous 1024 px; libellés masqués sous 1536 px, conformément au HTML.
- Tests : 22 contrôles réussis lors de la suite; le test supplémentaire du seuil mobile a révélé un débordement, corrigé puis vérifié avec succès. Analyse Dart finale sans erreur.

Validation visuelle finale : bouton latéral ouvert/réduit vérifié à 989 px; hamburger absent sur ordinateur. Infobulle SC-IT vérifiée au clic : 11 actions sur le regroupement 31/10/2026–06/11/2026. Captures finales dans ce dossier.

Suite finale après corrections : `flutter test test/ctc_ged_test.dart test/ctc_dashboard_test.dart` — 23 tests réussis. `dart analyze lib/features/ctc test/ctc_ged_test.dart` — aucune erreur.
