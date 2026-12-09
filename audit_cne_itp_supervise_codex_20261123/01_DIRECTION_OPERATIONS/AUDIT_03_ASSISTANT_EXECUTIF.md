# AUDIT 03 — Assistant exécutif (`assistant_executif`)

Révision indépendante supervisée Codex, 23/11/2026, dépôt e610a29d. Investigation initiale : sous-agent spécialisé audit03, réellement exécuté ; contre-vérifications et réécriture finale : directeur. Cette version remplace, pour CETTE mission, les copies sujettes aux écritures concurrentes de l’autre session. Aucun correctif applicatif.

## 1. Identification

Mission 03 ; poste : Assistant exécutif ; sous-rôle historique : `assistant_executif` ; pôle historique : Direction des opérations. Ce numéro n’est ni un numéro de poste ST v3 ni une habilitation Phoenix. Modules et preuves : apps/governance/st_admin.py:54-60,63-118,166-207 ; st_admin_models.py:11-38 ; web/ctc_views.py:1031-1165 ; api/v1/mobile/ctc_views.py:339-362.

## 2. Mission professionnelle

Enregistrer une réception contrôlée, distinguer brouillon/anomalie/enregistrement, conserver les pièces et décider les demandes autorisées sans attribuer implicitement des droits.

Source pédagogique : Guide du formateur CNE-ITP V3, 29/10/2026, fiche G03, p.28. Les responsabilités institutionnelles et toute attribution effective restent soumises au référentiel/mandat confirmé. Le guide est un support de formation, pas une preuve de recette.

## 3. Fonctionnalités constatées

**CODE** : Réception ST : vote strictement supérieur à 75 %, pièces PROJECT et VOTE, rapport ultérieur, révision et accusé ; registre ; demandes web/mobile.

**TESTÉ** uniquement pour les opérations expressément attribuées au directeur ci-dessous et aux logs de `06_PREUVES/RESULTATS_TESTS/`. L’existence d’un test non exécuté ou d’un bouton dans un gabarit ne reçoit pas ce niveau. **VISIBLE** seulement si la capture authentifiée figure au registre final UI et a été inspectée ; aucun rendu propre au sous-agent revendiqué.

## 4. Fonctionnalités manquantes

| Besoin professionnel | Source et attendu | Comportement actuel / preuve | Conséquence |
|---|---|---|---|
| Bordereau et pièces attendues identifiables ; signal clair de remise à la GED ; décision motivée cohérente entre web et mobile. | Guide du formateur CNE-ITP V3, 29/10/2026, fiche G03, p.28 et contrats produit ci-dessous ; exigences nouvelles **À ARBITRER** | **CODE** : Le modèle de pièce ne distingue pas bordereau/PV_SC/annexe. Notifications de suivi ciblent les postes08/09. Le commentaire mobile est facultatif alors que le web le requiert. L’atelier GED voit bien un reçu sans rapport. Sources : apps/governance/st_admin.py:54-60,63-118,166-207 ; st_admin_models.py:11-38 ; web/ctc_views.py:1031-1165 ; api/v1/mobile/ctc_views.py:339-362. | Le titulaire doit recourir à une voie alternative ou attend une fonction non recettée ; aucune disponibilité complète déduite. |

Une absence de module, un défaut d’un module existant et un besoin nouveau restent séparés dans la consolidation.

## 5. Problèmes d’interface

**CODE** : Flux guidé et registre réels ; complétude documentaire et signal de transmission méritent une clarification. Audit mobile peut être alimenté par middleware : ne pas affirmer absence totale.

Les anciens composants orphelins ne sont pas des écrans **VISIBLE**. Le parcours mobile/dark propre à ce rôle et les actions finales restent **NON TESTÉ** sauf preuve explicite du registre UI. Le nombre de captures d’accueil ne mesure pas un nombre de workflows accomplis.

## 6. Bugs et incohérences

Réception/contrôles négatifs et retour couverts par suite_ciblee.xml ; divergence mobile et ciblage notifications restent CODE. Le test PV échoue 404 vs400, sans preuve de signature abusive.

Les identifiants AC renvoient à `07_CONSOLIDATION/ANOMALIES_CONSOLIDEES.md`, qui fixe preuve, étapes exactes, gravité P0-P3 et confiance. Une piste **CODE** ou **NON TESTÉ** ne devient jamais un dysfonctionnement exécuté par déduction.

## 7. Permissions

Poste06 ou sous-rôle selon la voie ; pièces privées et refus autres postes couverts par tests. Approbation et attribution effective de droits sont distinctes (Guide D.6 p9) : absence d’octroi automatique n’est pas un bug.

Contrôles réalisés uniquement sur identités et données fictives ; aucune habilitation réelle créée, aucune permission contournée. Les droits de lecture et d’écriture sont distingués.

## 8. Expérience utilisateur

Flux guidé et registre réels ; complétude documentaire et signal de transmission méritent une clarification. Audit mobile peut être alimenté par middleware : ne pas affirmer absence totale.

| Cas professionnel | Couverture exacte |
|---|---|
| Normal | Fonctions et segments **CODE/TESTÉ** cités §3 et §6 ; travail quotidien intégral **NON TESTÉ**. |
| Incomplet / donnée manquante | Contrôles lus et suites ciblées quand citées ; scénario complet propre au rôle **NON TESTÉ** si aucun test nommé. |
| Opération interdite | Refus légitimes décrits §7 ; seules sondes nommées prouvent une exécution. |
| Erreur plausible | Anomalies §6 ; gravité de la conséquence limitée à la preuve conservée. |
| Retour / correction | Voies décrites §3-6 ; ne pas inférer qu’un avis disparu d’une file est supprimé ou qu’une reprise est disponible. |

Lisibilité, accessibilité et performance réelles sont limitées aux captures/observations listées dans le transversal UI/UX ; aucune mesure de charge ou réseau externe.

## 9. Recommandations

Aligner le motif mobile/web ; clarifier notifications et liste des pièces ; conserver la séparation réception/indexation/introduction ; examiner l’attente400vs404 du test PV.

Recommandations uniquement : aucune correction de production dans ce mandat d’audit.

## 10. Verdict individuel

**Fonctionnel avec réserves.** Le socle identifié permet des opérations ciblées, mais les limites fonctionnelles, de parcours ou de contrôle décrites empêchent un verdict global « Fonctionnel et vérifié ». Les preuves dynamiques sont celles du directeur ; les scénarios non exécutés restent **NON TESTÉ**. Le rapport général précise la couverture globale et les réserves.

## Complément final du directeur — 25 novembre 2026

**TESTÉ**, campagne du 23/11 : accueil `assistant_executif` chargé avecHTTP200 et URL `/ctc/` sur compte fictif, desktop et mobile ; aucune erreurJS ni débordement horizontal détecté dans ces vues. **VISIBLE** seulement pour les captures personnellement inspectées ; le manifeste de capture ne remplace pas une inspection de chaque détail. Preuves : [manifeste19profils](../06_PREUVES/RESULTATS_TESTS/ui_19_roles.json), [capturedesktop](../06_PREUVES/CAPTURES/03_assistant_executif_desktop.png), [capturemobile](../06_PREUVES/CAPTURES/03_assistant_executif_mobile.png). Ceci ne recettait pas les cinq cas métier complets.

**TESTÉ** : vue `assistant_executif` du poste fictif ST06, bascule sombre et capturemobile ; aucun débordement mesuré. [Résultatfocus](../06_PREUVES/RESULTATS_TESTS/ui_focus.json). Ce poste ST ne doit pas être confondu avec le numéro de mission.
