# AUDIT 01 — Coordonnateur principal (`coordonnateur_principal`)

Révision indépendante supervisée Codex, 23/11/2026, dépôt e610a29d. Investigation initiale : sous-agent spécialisé audit01, réellement exécuté ; contre-vérifications et réécriture finale : directeur. Cette version remplace, pour CETTE mission, les copies sujettes aux écritures concurrentes de l’autre session. Aucun correctif applicatif.

## 1. Identification

Mission 01 ; poste : Coordonnateur principal ; sous-rôle historique : `coordonnateur_principal` ; pôle historique : Direction des opérations. Ce numéro n’est ni un numéro de poste ST v3 ni une habilitation Phoenix. Modules et preuves : web/ctc_views.py:1342-1393,1440-1494,1547-1600 ; apps/governance/st_spaces.py:89-95.

## 2. Mission professionnelle

Superviser les dossiers, autoriser leur introduction après contrôle documentaire, gérer les retours et préparer la transmission au Pilotage.

Source pédagogique : Guide du formateur CNE-ITP V3, 29/10/2026, fiche G01, p.26. Les responsabilités institutionnelles et toute attribution effective restent soumises au référentiel/mandat confirmé. Le guide est un support de formation, pas une preuve de recette.

## 3. Fonctionnalités constatées

**CODE** : Contexte et lecture transversale ; validation d’introduction ; renvoi motivé ; transmission serveur ; instructions et suivi de demandes.

**TESTÉ** uniquement pour les opérations expressément attribuées au directeur ci-dessous et aux logs de `06_PREUVES/RESULTATS_TESTS/`. L’existence d’un test non exécuté ou d’un bouton dans un gabarit ne reçoit pas ce niveau. **VISIBLE** seulement si la capture authentifiée figure au registre final UI et a été inspectée ; aucun rendu propre au sous-agent revendiqué.

## 4. Fonctionnalités manquantes

| Besoin professionnel | Source et attendu | Comportement actuel / preuve | Conséquence |
|---|---|---|---|
| Une entrée identique depuis les deux écrans ; interface de transmission accessible ; décision finale et arbitrage effectifs. | Guide du formateur CNE-ITP V3, 29/10/2026, fiche G01, p.26 et contrats produit ci-dessous ; exigences nouvelles **À ARBITRER** | **CODE** : La voie /validation/ ne crée pas les examens ; les anciens composants de transmission/arbitrage ne sont pas montés dans le dashboard refondu. La décision finale répond explicitement 409. Sources : web/ctc_views.py:1342-1393,1440-1494,1547-1600 ; apps/governance/st_spaces.py:89-95. | Le titulaire doit recourir à une voie alternative ou attend une fonction non recettée ; aucune disponibilité complète déduite. |

Une absence de module, un défaut d’un module existant et un besoin nouveau restent séparés dans la consolidation.

## 5. Problèmes d’interface

**CODE** : Deux commandes d’entrée de même finalité ont des effets différents. La liste des retards n’est pas une décision d’arbitrage.

Les anciens composants orphelins ne sont pas des écrans **VISIBLE**. Le parcours mobile/dark propre à ce rôle et les actions finales restent **NON TESTÉ** sauf preuve explicite du registre UI. Le nombre de captures d’accueil ne mesure pas un nombre de workflows accomplis.

## 6. Bugs et incohérences

AC-03, AC-04, AC-05, AC-06 ; pistes CODE décision finale/arbitrage à distinguer des transitions reproduites.

Les identifiants AC renvoient à `07_CONSOLIDATION/ANOMALIES_CONSOLIDEES.md`, qui fixe preuve, étapes exactes, gravité P0-P3 et confiance. Une piste **CODE** ou **NON TESTÉ** ne devient jamais un dysfonctionnement exécuté par déduction.

## 7. Permissions

Coordonnateurs exigés côté serveur pour introduction, renvoi et transmission. Le refus d’indexer à leur place est légitime. Le rôle de création d’instruction reste plus large que l’interface de coordination (ctc_views.py:1716-1765).

Contrôles réalisés uniquement sur identités et données fictives ; aucune habilitation réelle créée, aucune permission contournée. Les droits de lecture et d’écriture sont distingués.

## 8. Expérience utilisateur

Deux commandes d’entrée de même finalité ont des effets différents. La liste des retards n’est pas une décision d’arbitrage.

| Cas professionnel | Couverture exacte |
|---|---|
| Normal | Fonctions et segments **CODE/TESTÉ** cités §3 et §6 ; travail quotidien intégral **NON TESTÉ**. |
| Incomplet / donnée manquante | Contrôles lus et suites ciblées quand citées ; scénario complet propre au rôle **NON TESTÉ** si aucun test nommé. |
| Opération interdite | Refus légitimes décrits §7 ; seules sondes nommées prouvent une exécution. |
| Erreur plausible | Anomalies §6 ; gravité de la conséquence limitée à la preuve conservée. |
| Retour / correction | Voies décrites §3-6 ; ne pas inférer qu’un avis disparu d’une file est supprimé ou qu’une reprise est disponible. |

Lisibilité, accessibilité et performance réelles sont limitées aux captures/observations listées dans le transversal UI/UX ; aucune mesure de charge ou réseau externe.

## 9. Recommandations

Unifier l’introduction et son initialisation ; rendre la sortie atomique ; invalider une transmission après renvoi ; rétablir les accès aux décisions en conservant les contrôles serveur.

Recommandations uniquement : aucune correction de production dans ce mandat d’audit.

## 10. Verdict individuel

**Partiellement fonctionnel.** Le socle identifié permet des opérations ciblées, mais les limites fonctionnelles, de parcours ou de contrôle décrites empêchent un verdict global « Fonctionnel et vérifié ». Les preuves dynamiques sont celles du directeur ; les scénarios non exécutés restent **NON TESTÉ**. Le rapport général précise la couverture globale et les réserves.

## Complément final du directeur — 25 novembre 2026

**TESTÉ**, campagne du 23/11 : accueil `coordonnateur_principal` chargé avecHTTP200 et URL `/ctc/` sur compte fictif, desktop et mobile ; aucune erreurJS ni débordement horizontal détecté dans ces vues. **VISIBLE** seulement pour les captures personnellement inspectées ; le manifeste de capture ne remplace pas une inspection de chaque détail. Preuves : [manifeste19profils](../06_PREUVES/RESULTATS_TESTS/ui_19_roles.json), [capturedesktop](../06_PREUVES/CAPTURES/01_coordonnateur_principal_desktop.png), [capturemobile](../06_PREUVES/CAPTURES/01_coordonnateur_principal_mobile.png). Ceci ne recettait pas les cinq cas métier complets.

**TESTÉ** : vue `coordination` du poste fictif ST01, bascule sombre et capturemobile ; aucun débordement mesuré. [Résultatfocus](../06_PREUVES/RESULTATS_TESTS/ui_focus.json). Ce poste ST ne doit pas être confondu avec le numéro de mission.
