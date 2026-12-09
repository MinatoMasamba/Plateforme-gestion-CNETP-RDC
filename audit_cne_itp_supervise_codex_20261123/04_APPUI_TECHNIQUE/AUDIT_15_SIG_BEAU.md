# AUDIT 15 — Cartographe BEAU (`sig_beau`)

Révision indépendante supervisée Codex, 23/11/2026, dépôt e610a29d. Investigation initiale : sous-agent spécialisé audit15, réellement exécuté ; contre-vérifications et réécriture finale : directeur. Cette version remplace, pour CETTE mission, les copies sujettes aux écritures concurrentes de l’autre session. Aucun correctif applicatif.

## 1. Identification

Mission 15 ; poste : Cartographe BEAU ; sous-rôle historique : `sig_beau` ; pôle historique : Bureau d’appui technique et numérique. Ce numéro n’est ni un numéro de poste ST v3 ni une habilitation Phoenix. Modules et preuves : web/ctc_views.py:73-78,421-422 ; apps/governance/models.py:770-779,857-873 ; templates/ctc/composants/serveur_sig.html ; apps/governance/admin.py:384-394.

## 2. Mission professionnelle

Contrôler et préparer les pièces cartographiques ; exécuter le traitement SIG uniquement si le service a été démontré, sinon remettre une fiche de réserve.

Source pédagogique : Guide du formateur CNE-ITP V3, 29/10/2026, fiche G15, p.40. Les responsabilités institutionnelles et toute attribution effective restent soumises au référentiel/mandat confirmé. Le guide est un support de formation, pas une preuve de recette.

## 3. Fonctionnalités constatées

**CODE** : Profil et visibilité GEOSPATIAL ; aiguillage requires_sig ; méthode mark_sig_completed ; documents généraux et rapport S-SIG ailleurs dans la plateforme.

**TESTÉ** uniquement pour les opérations expressément attribuées au directeur ci-dessous et aux logs de `06_PREUVES/RESULTATS_TESTS/`. L’existence d’un test non exécuté ou d’un bouton dans un gabarit ne reçoit pas ce niveau. **VISIBLE** seulement si la capture authentifiée figure au registre final UI et a été inspectée ; aucun rendu propre au sous-agent revendiqué.

## 4. Fonctionnalités manquantes

| Besoin professionnel | Source et attendu | Comportement actuel / preuve | Conséquence |
|---|---|---|---|
| Une voie applicative de dépôt/consultation/clôture quand requires_sig est activé. | Guide du formateur CNE-ITP V3, 29/10/2026, fiche G15, p.40 et contrats produit ci-dessous ; exigences nouvelles **À ARBITRER** | **CODE** : Composant SIG ancien orphelin, aucune route de clôture trouvée ; mark_sig_completed n’a pas d’appelant métier retrouvé. Guide D.5/G15 réserve déjà la démonstration SIG. Sources : web/ctc_views.py:73-78,421-422 ; apps/governance/models.py:770-779,857-873 ; templates/ctc/composants/serveur_sig.html ; apps/governance/admin.py:384-394. | Le titulaire doit recourir à une voie alternative ou attend une fonction non recettée ; aucune disponibilité complète déduite. |

Une absence de module, un défaut d’un module existant et un besoin nouveau restent séparés dans la consolidation.

## 5. Problèmes d’interface

**CODE** : La fiche documentaire reste utilisable hors service spatial ; ne pas montrer comme disponible une maquette orpheline.

Les anciens composants orphelins ne sont pas des écrans **VISIBLE**. Le parcours mobile/dark propre à ce rôle et les actions finales restent **NON TESTÉ** sauf preuve explicite du registre UI. Le nombre de captures d’accueil ne mesure pas un nombre de workflows accomplis.

## 6. Bugs et incohérences

AC-13 CODE impasse conditionnelle GEOSPATIAL ; aucune clôture SIG réellement exécutée. Dépôt cartographique intégré INDISPONIBLE dans le périmètre étudié.

Les identifiants AC renvoient à `07_CONSOLIDATION/ANOMALIES_CONSOLIDEES.md`, qui fixe preuve, étapes exactes, gravité P0-P3 et confiance. Une piste **CODE** ou **NON TESTÉ** ne devient jamais un dysfonctionnement exécuté par déduction.

## 7. Permissions

Drapeau d’affichage ne prouve pas contrôle d’écriture. L’absence d’endpoint n’est pas une faille de permission. Admin historique modifiable n’est pas le PhoenixReadOnlyAdmin.

Contrôles réalisés uniquement sur identités et données fictives ; aucune habilitation réelle créée, aucune permission contournée. Les droits de lecture et d’écriture sont distingués.

## 8. Expérience utilisateur

La fiche documentaire reste utilisable hors service spatial ; ne pas montrer comme disponible une maquette orpheline.

| Cas professionnel | Couverture exacte |
|---|---|
| Normal | Fonctions et segments **CODE/TESTÉ** cités §3 et §6 ; travail quotidien intégral **NON TESTÉ**. |
| Incomplet / donnée manquante | Contrôles lus et suites ciblées quand citées ; scénario complet propre au rôle **NON TESTÉ** si aucun test nommé. |
| Opération interdite | Refus légitimes décrits §7 ; seules sondes nommées prouvent une exécution. |
| Erreur plausible | Anomalies §6 ; gravité de la conséquence limitée à la preuve conservée. |
| Retour / correction | Voies décrites §3-6 ; ne pas inférer qu’un avis disparu d’une file est supprimé ou qu’une reprise est disponible. |

Lisibilité, accessibilité et performance réelles sont limitées aux captures/observations listées dans le transversal UI/UX ; aucune mesure de charge ou réseau externe.

## 9. Recommandations

Clarifier applicabilité SIG et responsable ; construire ou documenter une clôture contrôlée avant activation de requires_sig ; conserver réserve de formation.

Recommandations uniquement : aucune correction de production dans ce mandat d’audit.

## 10. Verdict individuel

**Partiellement fonctionnel.** Le socle identifié permet des opérations ciblées, mais les limites fonctionnelles, de parcours ou de contrôle décrites empêchent un verdict global « Fonctionnel et vérifié ». Les preuves dynamiques sont celles du directeur ; les scénarios non exécutés restent **NON TESTÉ**. Le rapport général précise la couverture globale et les réserves.

## Complément final du directeur — 25 novembre 2026

**TESTÉ**, campagne du 23/11 : accueil `sig_beau` chargé avecHTTP200 et URL `/ctc/` sur compte fictif, desktop et mobile ; aucune erreurJS ni débordement horizontal détecté dans ces vues. **VISIBLE** seulement pour les captures personnellement inspectées ; le manifeste de capture ne remplace pas une inspection de chaque détail. Preuves : [manifeste19profils](../06_PREUVES/RESULTATS_TESTS/ui_19_roles.json), [capturedesktop](../06_PREUVES/CAPTURES/15_sig_beau_desktop.png), [capturemobile](../06_PREUVES/CAPTURES/15_sig_beau_mobile.png). Ceci ne recettait pas les cinq cas métier complets.
