# Comparaison CTC Django / Flutter Web

Captures Chromium à 1440 × 900 et 390 × 844, avec le même compte CTC local. Les captures `verified_web_*` reprennent la référence Django enregistrée avant les dernières modifications Flutter ; le template Django n'a pas été modifié.

## Trois passes de correction

1. Le serveur Flutter de développement chargeait encore ses modules au moment des premières captures : écran blanc. Une compilation Web optimisée a permis la comparaison.
2. La session de capture Flutter était mal encodée, puis le compte CTC sans nom d'affichage déclenchait une exception dans les initiales. La session et l'en-tête ont été corrigés ; les appels CTC répondaient en HTTP 200.
3. La comparaison visuelle a conduit au menu fourni par le serveur selon le rôle, à la carte des droits, aux répartitions réelles des normes et à un en-tête mobile lisible. Le clic mobile vers « Dossiers normatifs » a révélé une carte comprimée ; la référence, le titre et l'étape sont maintenant lisibles.

## Captures finales

| Largeur | Django | Flutter |
|---|---|---|
| Desktop | `verified_web_1440.png` | `verified_flutter_1440.png` |
| Mobile | `verified_web_390.png` | `verified_flutter_390.png` |
| Dossier mobile | — | `verified_flutter_dossiers_390.png` |

## Résultat et limites

- Les compteurs affichés sur les deux tableaux de bord coïncident pour le compte utilisé : 1 dossier, 0 assignation, 25 normes suivies, 0 tâche en retard.
- Le menu Flutter affiche les rubriques du rôle `it_sg_itp` renvoyées par l'API. Les répartitions par statut et groupe viennent aussi de l'API.
- L'écran final et l'ouverture du dossier mobile n'ont produit aucune erreur JavaScript ; les quatre appels API observés ont répondu en HTTP 200.
- La mise en page est proche mais pas identique pixel par pixel : Django affiche notamment un graphique circulaire, Flutter des barres de répartition.
- Plusieurs modules CTC secondaires restent sans contrat API mobile métier complet. Leur interface affiche une indisponibilité explicite lorsque les données ne sont pas branchées ; cette comparaison valide le tableau de bord et le parcours dossier mobile, pas ces workflows.

## Suite : demandes opérationnelles

L'écran « Assistant Exécutif » utilise désormais `GET /api/v1/mobile/ctc/requests/` et la décision utilise `POST /api/v1/mobile/ctc/{id}/review_request/`. La liste n'expose les demandes qu'au poste Assistant Exécutif. Le serveur vérifie aussi le gel de plateforme et refuse une seconde décision sur la même demande.

La capture `assistant_flutter_requests_390.png` montre le compte local Assistant Exécutif avec 0 demande en attente ; aucune décision réelle n'a été envoyée pendant la capture. Trois tests API et un test Flutter simulé couvrent le circuit de décision. Les autres modules CTC secondaires restent à brancher sur leurs contrats métier propres.

Vérifications : `flutter analyze --no-pub` et `manage.py check` sans erreur ; onze tests Flutter CTC ciblés réussis ; six tests API réussis avec `--nomigrations` ; build Web réussi. La suite Flutter complète a 79 réussites et 12 échecs dans `expert_editor_test.dart` (assertion `ListTile`), hors du périmètre CTC vérifié ici.

## Suivi statistique

La vue Flutter « Suivi statistique » lit désormais les compteurs `norm_count`, `sc_count`, `group_count`, `task_count` et `overdue_count` issus de `build_ctc_statistics`, ainsi que les répartitions par statut et par groupe. Elle ne montre plus de pourcentage fixe. Les indicateurs tiennent sur deux colonnes à 390 px et quatre colonnes sur desktop.

Captures comparables : `stats_final_web_390.png`, `stats_final_flutter_stats_390.png`, `stats_final_web_1440.png`, `stats_final_flutter_stats_1440.png`. Les valeurs concordent : 25 normes, 8 CTM et 38 groupes ; aucune tâche enregistrée. La première capture Django montrait des zéros pendant son animation de comptage ; la capture finale attend la fin de cette animation. La version Flutter affiche les répartitions en barres plutôt qu'en anneau. Les appels API de la capture finale répondent en HTTP 200 sans erreur JavaScript.

## Annuaire et traçabilité

Les écrans Flutter lisent maintenant l'annuaire et le journal CTC/CTM via deux endpoints mobiles en lecture seule. Les statuts d'affectation sont repris tels qu'enregistrés : « Affectation proposée » reste distinct d'une affectation validée. Le référentiel local affiché est `reorganisation-2026-10-15 · Proposée`. L'annuaire affiche 157 experts, 0 profil complet, 157 profils à compléter et 125 sans connexion connue ; ces chiffres proviennent du même service que le Web Django. Captures : `experts_verified_web_390.png`, `experts_final_flutter_experts_390.png`, `experts_final_flutter_experts_1440.png`.

La traçabilité affiche 40 entrées dans la base locale, avec recherche. Captures : `trace_final_web_390.png`, `trace_final_flutter_tracabilite_390.png`. Les deux nouveaux endpoints ont répondu en HTTP 200 dans Chromium. La version Flutter utilise des cartes lisibles sur mobile ; Django utilise un tableau plus dense.

## Instructions

La grille Flutter ne crée plus sept CTM fictifs. Elle affiche la liste et le nombre de CTM de l'API, puis la dernière instruction spécifique ou générale réellement enregistrée pour chacun. La création et la modification des instructions restent sur le circuit Django existant ; la vue Flutter actuelle est en lecture seule.

Captures : `instructions_final_web_390.png`, `instructions_final_flutter_instructions_390.png`, ainsi que les variantes à 1440 px. La base locale contient 8 CTM et une instruction générale « Normes géotechniques prioritaires » ; les deux vues l'affichent. L'endpoint mobile des instructions a répondu en HTTP 200, sans erreur JavaScript observée.

## Homologations et archives

Les deux listes Flutter interrogent maintenant les statuts persistés `HOMOLOGATED`/`PUBLISHED` et `ARCHIVED` ; elles ne concluent plus à une absence avant la réponse du serveur. La base locale utilisée pour les captures contient actuellement 0 norme dans chacun de ces statuts. Un test API crée des normes dans chaque état pour vérifier le filtrage ; un test Flutter vérifie l'affichage d'une norme archivée.
