# AUDIT 04 — Expert de veille ACGT (`veille_acgt`)

Révision indépendante supervisée Codex, 23/11/2026, dépôt e610a29d. Investigation initiale : sous-agent spécialisé audit04, réellement exécuté ; contre-vérifications et réécriture finale : directeur. Cette version remplace, pour CETTE mission, les copies sujettes aux écritures concurrentes de l’autre session. Aucun correctif applicatif.

## 1. Identification

Mission 04 ; poste : Expert de veille ACGT ; sous-rôle historique : `veille_acgt` ; pôle historique : Analyse et ingénierie documentaire. Ce numéro n’est ni un numéro de poste ST v3 ni une habilitation Phoenix. Modules et preuves : web/ctc_views.py:149-195,618-638,1248-1293 ; apps/validation/models.py:45-62 ; api/v1/norms/serializers.py:152,190,364 ; apps/core/ctc_audit.py:136-140.

## 2. Mission professionnelle

Examiner les références internationales, produire un avis d’harmonisation et exercer la décision ISO attribuée à ACGT.

Source pédagogique : Guide du formateur CNE-ITP V3, 29/10/2026, fiche G04, p.29. Les responsabilités institutionnelles et toute attribution effective restent soumises au référentiel/mandat confirmé. Le guide est un support de formation, pas une preuve de recette.

## 3. Fonctionnalités constatées

**CODE** : ISOReview, notes, décision serveur avec assignation individuelle et phase MULTI_REVIEW ; références générales Norme.iso_reference et arso_reference ; historique textuel via audit.

**TESTÉ** uniquement pour les opérations expressément attribuées au directeur ci-dessous et aux logs de `06_PREUVES/RESULTATS_TESTS/`. L’existence d’un test non exécuté ou d’un bouton dans un gabarit ne reçoit pas ce niveau. **VISIBLE** seulement si la capture authentifiée figure au registre final UI et a été inspectée ; aucun rendu propre au sous-agent revendiqué.

## 4. Fonctionnalités manquantes

| Besoin professionnel | Source et attendu | Comportement actuel / preuve | Conséquence |
|---|---|---|---|
| Accéder à l’examen depuis son assignation, relire son avis et retrouver les références spécifiques à l’examen. | Guide du formateur CNE-ITP V3, 29/10/2026, fiche G04, p.29 et contrats produit ci-dessous ; exigences nouvelles **À ARBITRER** | **CODE** : L’assignation mène au lecteur ; le widget ISO ancien n’est plus inclus. ISOReview.iso_references n’est pas raccordé au formulaire de décision ; une attribution peut viser SG tout en réservant le POST à ACGT. Sources : web/ctc_views.py:149-195,618-638,1248-1293 ; apps/validation/models.py:45-62 ; api/v1/norms/serializers.py:152,190,364 ; apps/core/ctc_audit.py:136-140. | Le titulaire doit recourir à une voie alternative ou attend une fonction non recettée ; aucune disponibilité complète déduite. |

Une absence de module, un défaut d’un module existant et un besoin nouveau restent séparés dans la consolidation.

## 5. Problèmes d’interface

**CODE** : Le lecteur permet la consultation, mais pas le geste professionnel de décision dans le chemin étudié. Les anciennes notes ne sont pas globalement perdues.

Les anciens composants orphelins ne sont pas des écrans **VISIBLE**. Le parcours mobile/dark propre à ce rôle et les actions finales restent **NON TESTÉ** sauf preuve explicite du registre UI. Le nombre de captures d’accueil ne mesure pas un nombre de workflows accomplis.

## 6. Bugs et incohérences

AC-07 TESTÉ attributionSG et403 ; AC-09 CODE parcours de décision orphelin. Références générales présentes : aucune absence globale de références affirmée.

Les identifiants AC renvoient à `07_CONSOLIDATION/ANOMALIES_CONSOLIDEES.md`, qui fixe preuve, étapes exactes, gravité P0-P3 et confiance. Une piste **CODE** ou **NON TESTÉ** ne devient jamais un dysfonctionnement exécuté par déduction.

## 7. Permissions

Le refus SG est légitime ; le défaut tient à l’attribution incohérente. ACGT ne doit pas décider un examen d’autrui.

Contrôles réalisés uniquement sur identités et données fictives ; aucune habilitation réelle créée, aucune permission contournée. Les droits de lecture et d’écriture sont distingués.

## 8. Expérience utilisateur

Le lecteur permet la consultation, mais pas le geste professionnel de décision dans le chemin étudié. Les anciennes notes ne sont pas globalement perdues.

| Cas professionnel | Couverture exacte |
|---|---|
| Normal | Fonctions et segments **CODE/TESTÉ** cités §3 et §6 ; travail quotidien intégral **NON TESTÉ**. |
| Incomplet / donnée manquante | Contrôles lus et suites ciblées quand citées ; scénario complet propre au rôle **NON TESTÉ** si aucun test nommé. |
| Opération interdite | Refus légitimes décrits §7 ; seules sondes nommées prouvent une exécution. |
| Erreur plausible | Anomalies §6 ; gravité de la conséquence limitée à la preuve conservée. |
| Retour / correction | Voies décrites §3-6 ; ne pas inférer qu’un avis disparu d’une file est supprimé ou qu’une reprise est disponible. |

Lisibilité, accessibilité et performance réelles sont limitées aux captures/observations listées dans le transversal UI/UX ; aucune mesure de charge ou réseau externe.

## 9. Recommandations

Aligner attribution et rôle décisionnaire confirmé ; raccorder un formulaire autorisé et un historique métier ; exposer les références utiles sans présumer un outil de traduction requis.

Recommandations uniquement : aucune correction de production dans ce mandat d’audit.

## 10. Verdict individuel

**Partiellement fonctionnel.** Le socle identifié permet des opérations ciblées, mais les limites fonctionnelles, de parcours ou de contrôle décrites empêchent un verdict global « Fonctionnel et vérifié ». Les preuves dynamiques sont celles du directeur ; les scénarios non exécutés restent **NON TESTÉ**. Le rapport général précise la couverture globale et les réserves.

## Complément final du directeur — 25 novembre 2026

**TESTÉ**, campagne du 23/11 : accueil `veille_acgt` chargé avecHTTP200 et URL `/ctc/` sur compte fictif, desktop et mobile ; aucune erreurJS ni débordement horizontal détecté dans ces vues. **VISIBLE** seulement pour les captures personnellement inspectées ; le manifeste de capture ne remplace pas une inspection de chaque détail. Preuves : [manifeste19profils](../06_PREUVES/RESULTATS_TESTS/ui_19_roles.json), [capturedesktop](../06_PREUVES/CAPTURES/04_veille_acgt_desktop.png), [capturemobile](../06_PREUVES/CAPTURES/04_veille_acgt_mobile.png). Ceci ne recettait pas les cinq cas métier complets.

**TESTÉ/VISIBLE**, directeur : clic de l’assignation ACGT vers un lecteur sans bouton Accepter dans le scénario. [Capture](../06_PREUVES/CAPTURES/focus_ACGT_lecteur.png). Le projet synthétique n’avait pas de version lisible ; cette capture ne constitue pas une recette d’examen complet. Le raccordement absent est aussi étayé par le code des inclusions.
