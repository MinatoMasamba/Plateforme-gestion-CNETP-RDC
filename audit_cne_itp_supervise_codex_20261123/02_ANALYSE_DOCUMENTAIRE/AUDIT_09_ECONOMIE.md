# AUDIT 09 — Économiste FONER (`economiste_foner`)

Révision indépendante supervisée Codex, 23/11/2026, dépôt e610a29d. Investigation initiale : sous-agent spécialisé audit09, réellement exécuté ; contre-vérifications et réécriture finale : directeur. Cette version remplace, pour CETTE mission, les copies sujettes aux écritures concurrentes de l’autre session. Aucun correctif applicatif.

## 1. Identification

Mission 09 ; poste : Économiste FONER ; sous-rôle historique : `economiste_foner` ; pôle historique : Analyse et ingénierie documentaire. Ce numéro n’est ni un numéro de poste ST v3 ni une habilitation Phoenix. Modules et preuves : apps/validation/models.py:91-113 ; web/ctc_views.py:64,1248-1293 ; templates/pilotage/composants/widget_validation_financiere.html.

## 2. Mission professionnelle

Produire un avis économique motivé avec unités, hypothèses, méthode et sources, sans présumer qu’un calcul automatique est une exigence officielle.

Source pédagogique : Guide du formateur CNE-ITP V3, 29/10/2026, fiche G09, p.34. Les responsabilités institutionnelles et toute attribution effective restent soumises au référentiel/mandat confirmé. Le guide est un support de formation, pas une preuve de recette.

## 3. Fonctionnalités constatées

**CODE** : EconomicReview avec coûts/durée/taux/coût cycle de vie ; décision assignée ; notes auditées ; synthèse Pilotage sous droits financiers.

**TESTÉ** uniquement pour les opérations expressément attribuées au directeur ci-dessous et aux logs de `06_PREUVES/RESULTATS_TESTS/`. L’existence d’un test non exécuté ou d’un bouton dans un gabarit ne reçoit pas ce niveau. **VISIBLE** seulement si la capture authentifiée figure au registre final UI et a été inspectée ; aucun rendu propre au sous-agent revendiqué.

## 4. Fonctionnalités manquantes

| Besoin professionnel | Source et attendu | Comportement actuel / preuve | Conséquence |
|---|---|---|---|
| Renseigner et relire les hypothèses de l’avis dans le parcours économique. | Guide du formateur CNE-ITP V3, 29/10/2026, fiche G09, p.34 et contrats produit ci-dessous ; exigences nouvelles **À ARBITRER** | **CODE** : Champs chiffrés et calcul non raccordés à la décision. Une approbation sans coût ni note est acceptée. Widget ancien orphelin ; mapping ECONOMIST ne dépend pas de l’acronyme FONER. Sources : apps/validation/models.py:91-113 ; web/ctc_views.py:64,1248-1293 ; templates/pilotage/composants/widget_validation_financiere.html. | Le titulaire doit recourir à une voie alternative ou attend une fonction non recettée ; aucune disponibilité complète déduite. |

Une absence de module, un défaut d’un module existant et un besoin nouveau restent séparés dans la consolidation.

## 5. Problèmes d’interface

**CODE** : Consultation possible, mais avis et hypothèses ne sont pas réunis dans un formulaire professionnel actif retrouvé.

Les anciens composants orphelins ne sont pas des écrans **VISIBLE**. Le parcours mobile/dark propre à ce rôle et les actions finales restent **NON TESTÉ** sauf preuve explicite du registre UI. Le nombre de captures d’accueil ne mesure pas un nombre de workflows accomplis.

## 6. Bugs et incohérences

AC-10 TESTÉ APPROVED avec commentaires vides et lifecycle_cost_usd nul. Absence de calcul intégré CODE ; méthode automatisée attendue À ARBITRER.

Les identifiants AC renvoient à `07_CONSOLIDATION/ANOMALIES_CONSOLIDEES.md`, qui fixe preuve, étapes exactes, gravité P0-P3 et confiance. Une piste **CODE** ou **NON TESTÉ** ne devient jamais un dysfonctionnement exécuté par déduction.

## 7. Permissions

Sous-rôle, assignation et phase contrôlés. Lecture financière Pilotage n’est pas une fuite démontrée. Notes anciennes conservables par audit.

Contrôles réalisés uniquement sur identités et données fictives ; aucune habilitation réelle créée, aucune permission contournée. Les droits de lecture et d’écriture sont distingués.

## 8. Expérience utilisateur

Consultation possible, mais avis et hypothèses ne sont pas réunis dans un formulaire professionnel actif retrouvé.

| Cas professionnel | Couverture exacte |
|---|---|
| Normal | Fonctions et segments **CODE/TESTÉ** cités §3 et §6 ; travail quotidien intégral **NON TESTÉ**. |
| Incomplet / donnée manquante | Contrôles lus et suites ciblées quand citées ; scénario complet propre au rôle **NON TESTÉ** si aucun test nommé. |
| Opération interdite | Refus légitimes décrits §7 ; seules sondes nommées prouvent une exécution. |
| Erreur plausible | Anomalies §6 ; gravité de la conséquence limitée à la preuve conservée. |
| Retour / correction | Voies décrites §3-6 ; ne pas inférer qu’un avis disparu d’une file est supprimé ou qu’une reprise est disponible. |

Lisibilité, accessibilité et performance réelles sont limitées aux captures/observations listées dans le transversal UI/UX ; aucune mesure de charge ou réseau externe.

## 9. Recommandations

Raccorder les champs utiles et la motivation ; clarifier calcul et sources ; permettre relecture/reprise ; ne pas attribuer implicitement à une structure un mandat.

Recommandations uniquement : aucune correction de production dans ce mandat d’audit.

## 10. Verdict individuel

**Partiellement fonctionnel.** Le socle identifié permet des opérations ciblées, mais les limites fonctionnelles, de parcours ou de contrôle décrites empêchent un verdict global « Fonctionnel et vérifié ». Les preuves dynamiques sont celles du directeur ; les scénarios non exécutés restent **NON TESTÉ**. Le rapport général précise la couverture globale et les réserves.

## Complément final du directeur — 25 novembre 2026

**TESTÉ**, campagne du 23/11 : accueil `economiste_foner` chargé avecHTTP200 et URL `/ctc/` sur compte fictif, desktop et mobile ; aucune erreurJS ni débordement horizontal détecté dans ces vues. **VISIBLE** seulement pour les captures personnellement inspectées ; le manifeste de capture ne remplace pas une inspection de chaque détail. Preuves : [manifeste19profils](../06_PREUVES/RESULTATS_TESTS/ui_19_roles.json), [capturedesktop](../06_PREUVES/CAPTURES/09_economiste_foner_desktop.png), [capturemobile](../06_PREUVES/CAPTURES/09_economiste_foner_mobile.png). Ceci ne recettait pas les cinq cas métier complets.
