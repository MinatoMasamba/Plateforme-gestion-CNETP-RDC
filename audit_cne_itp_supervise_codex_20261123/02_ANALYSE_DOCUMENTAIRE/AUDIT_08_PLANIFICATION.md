# AUDIT 08 — Responsable de planification (`planification_recons`)

Révision indépendante supervisée Codex, 23/11/2026, dépôt e610a29d. Investigation initiale : sous-agent spécialisé audit08, réellement exécuté ; contre-vérifications et réécriture finale : directeur. Cette version remplace, pour CETTE mission, les copies sujettes aux écritures concurrentes de l’autre session. Aucun correctif applicatif.

## 1. Identification

Mission 08 ; poste : Responsable de planification ; sous-rôle historique : `planification_recons` ; pôle historique : Analyse et ingénierie documentaire. Ce numéro n’est ni un numéro de poste ST v3 ni une habilitation Phoenix. Modules et preuves : web/ctc_views.py:1170-1243 ; apps/validation/models.py:116-138 ; apps/governance/models.py:691-696,874-892 ; apps/governance/st_workday.py.

## 2. Mission professionnelle

Examiner chronogramme, jalons et dépendances et rendre une validation de planification distincte du visa scientifique.

Source pédagogique : Guide du formateur CNE-ITP V3, 29/10/2026, fiche G08, p.33. Les responsabilités institutionnelles et toute attribution effective restent soumises au référentiel/mandat confirmé. Le guide est un support de formation, pas une preuve de recette.

## 3. Fonctionnalités constatées

**CODE** : ScheduleReview planner séparé scientist ; notes et statut ; tâches Tache.due_date/blocked_by et suivi réel st_workday ailleurs dans la plateforme.

**TESTÉ** uniquement pour les opérations expressément attribuées au directeur ci-dessous et aux logs de `06_PREUVES/RESULTATS_TESTS/`. L’existence d’un test non exécuté ou d’un bouton dans un gabarit ne reçoit pas ce niveau. **VISIBLE** seulement si la capture authentifiée figure au registre final UI et a été inspectée ; aucun rendu propre au sous-agent revendiqué.

## 4. Fonctionnalités manquantes

| Besoin professionnel | Source et attendu | Comportement actuel / preuve | Conséquence |
|---|---|---|---|
| Une décision limitée à sa phase et un chronogramme raccordé aux jalons/date de revue. | Guide du formateur CNE-ITP V3, 29/10/2026, fiche G08, p.33 et contrats produit ci-dessous ; exigences nouvelles **À ARBITRER** | **CODE** : La vue accepte une modification après INDUSTRIAL et garde le flag de complétude. Le widget méthodologie est orphelin ; planning ST-P1 est une autre surface, en partie placeholder, pas le même profil. Sources : web/ctc_views.py:1170-1243 ; apps/validation/models.py:116-138 ; apps/governance/models.py:691-696,874-892 ; apps/governance/st_workday.py. | Le titulaire doit recourir à une voie alternative ou attend une fonction non recettée ; aucune disponibilité complète déduite. |

Une absence de module, un défaut d’un module existant et un besoin nouveau restent séparés dans la consolidation.

## 5. Problèmes d’interface

**CODE** : Un avis de chronogramme en texte ne remplace pas un planning exploitable. Guide D.2 p8 affirme une garde de phase absente du code actuel.

Les anciens composants orphelins ne sont pas des écrans **VISIBLE**. Le parcours mobile/dark propre à ce rôle et les actions finales restent **NON TESTÉ** sauf preuve explicite du registre UI. Le nombre de captures d’accueil ne mesure pas un nombre de workflows accomplis.

## 6. Bugs et incohérences

AC-08 TESTÉ planner REJECTED après INDUSTRIAL avec all_reviews_completed toujours True ; COMPLETED testé sur branche scientifique partagée.

Les identifiants AC renvoient à `07_CONSOLIDATION/ANOMALIES_CONSOLIDEES.md`, qui fixe preuve, étapes exactes, gravité P0-P3 et confiance. Une piste **CODE** ou **NON TESTÉ** ne devient jamais un dysfonctionnement exécuté par déduction.

## 7. Permissions

Rôle et assignation vérifiés, colonnes séparées. Les tâches possèdent déjà échéances/dépendances : ne pas affirmer leur absence globale.

Contrôles réalisés uniquement sur identités et données fictives ; aucune habilitation réelle créée, aucune permission contournée. Les droits de lecture et d’écriture sont distingués.

## 8. Expérience utilisateur

Un avis de chronogramme en texte ne remplace pas un planning exploitable. Guide D.2 p8 affirme une garde de phase absente du code actuel.

| Cas professionnel | Couverture exacte |
|---|---|
| Normal | Fonctions et segments **CODE/TESTÉ** cités §3 et §6 ; travail quotidien intégral **NON TESTÉ**. |
| Incomplet / donnée manquante | Contrôles lus et suites ciblées quand citées ; scénario complet propre au rôle **NON TESTÉ** si aucun test nommé. |
| Opération interdite | Refus légitimes décrits §7 ; seules sondes nommées prouvent une exécution. |
| Erreur plausible | Anomalies §6 ; gravité de la conséquence limitée à la preuve conservée. |
| Retour / correction | Voies décrites §3-6 ; ne pas inférer qu’un avis disparu d’une file est supprimé ou qu’une reprise est disponible. |

Lisibilité, accessibilité et performance réelles sont limitées aux captures/observations listées dans le transversal UI/UX ; aucune mesure de charge ou réseau externe.

## 9. Recommandations

Ajouter les gardes de phase et une politique de réexamen ; rendre les statuts compréhensibles ; raccorder les dates/jalons utiles et documenter l’écart du guide.

Recommandations uniquement : aucune correction de production dans ce mandat d’audit.

## 10. Verdict individuel

**Partiellement fonctionnel.** Le socle identifié permet des opérations ciblées, mais les limites fonctionnelles, de parcours ou de contrôle décrites empêchent un verdict global « Fonctionnel et vérifié ». Les preuves dynamiques sont celles du directeur ; les scénarios non exécutés restent **NON TESTÉ**. Le rapport général précise la couverture globale et les réserves.

## Complément final du directeur — 25 novembre 2026

**TESTÉ**, campagne du 23/11 : accueil `planification_recons` chargé avecHTTP200 et URL `/ctc/` sur compte fictif, desktop et mobile ; aucune erreurJS ni débordement horizontal détecté dans ces vues. **VISIBLE** seulement pour les captures personnellement inspectées ; le manifeste de capture ne remplace pas une inspection de chaque détail. Preuves : [manifeste19profils](../06_PREUVES/RESULTATS_TESTS/ui_19_roles.json), [capturedesktop](../06_PREUVES/CAPTURES/08_planification_recons_desktop.png), [capturemobile](../06_PREUVES/CAPTURES/08_planification_recons_mobile.png). Ceci ne recettait pas les cinq cas métier complets.
