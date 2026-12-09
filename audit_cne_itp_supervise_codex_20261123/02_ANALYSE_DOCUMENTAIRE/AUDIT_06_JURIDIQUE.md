# AUDIT 06 — Expert juridique (`expert_juridique`)

Révision indépendante supervisée Codex, 23/11/2026, dépôt e610a29d. Investigation initiale : sous-agent spécialisé audit06, réellement exécuté ; contre-vérifications et réécriture finale : directeur. Cette version remplace, pour CETTE mission, les copies sujettes aux écritures concurrentes de l’autre session. Aucun correctif applicatif.

## 1. Identification

Mission 06 ; poste : Expert juridique ; sous-rôle historique : `expert_juridique` ; pôle historique : Analyse et ingénierie documentaire. Ce numéro n’est ni un numéro de poste ST v3 ni une habilitation Phoenix. Modules et preuves : apps/governance/st_legal.py:104-150 ; api/v1/st_legal_views.py:89-151 ; templates/ctc/app/components/legal_view.html ; api/v1/validation/views.py:121-132,270-311.

## 2. Mission professionnelle

Conduire le toilettage légistique et les avis juridiques ST en distinguant avis préparatoire, confirmation indépendante et décision normative.

Source pédagogique : Guide du formateur CNE-ITP V3, 29/10/2026, fiche G06, p.31. Les responsabilités institutionnelles et toute attribution effective restent soumises au référentiel/mandat confirmé. Le guide est un support de formation, pas une preuve de recette.

## 3. Fonctionnalités constatées

**CODE** : Espace ST juridique : réserves, complément, avis défavorable, pièces réception/GED, retour/correction, autre co-chef confirmateur et journal ; LegisticReview historique distinct.

**TESTÉ** uniquement pour les opérations expressément attribuées au directeur ci-dessous et aux logs de `06_PREUVES/RESULTATS_TESTS/`. L’existence d’un test non exécuté ou d’un bouton dans un gabarit ne reçoit pas ce niveau. **VISIBLE** seulement si la capture authentifiée figure au registre final UI et a été inspectée ; aucun rendu propre au sous-agent revendiqué.

## 4. Fonctionnalités manquantes

| Besoin professionnel | Source et attendu | Comportement actuel / preuve | Conséquence |
|---|---|---|---|
| Un contrôle de rôle/assignation/phase/gel équivalent sur la décision normative et une conservation de l’analyse avant correction. | Guide du formateur CNE-ITP V3, 29/10/2026, fiche G06, p.31 et contrats produit ci-dessous ; exigences nouvelles **À ARBITRER** | **CODE** : validate-ctc accepte le flag is_ctc_staff sans imposer juriste assigné, phase ou gel. save_opinion réutilise l’objet RETURNED et remplace son analyse ; la conservation intégrale de cette révision n’est pas prouvée. Sources : apps/governance/st_legal.py:104-150 ; api/v1/st_legal_views.py:89-151 ; templates/ctc/app/components/legal_view.html ; api/v1/validation/views.py:121-132,270-311. | Le titulaire doit recourir à une voie alternative ou attend une fonction non recettée ; aucune disponibilité complète déduite. |

Une absence de module, un défaut d’un module existant et un besoin nouveau restent séparés dans la consolidation.

## 5. Problèmes d’interface

**CODE** : Le métier juridique est bien plus outillé que dans les extraits initiaux. Le risque prioritaire porte sur les voies normatives concurrentes, pas une prétendue absence de réserves partout.

Les anciens composants orphelins ne sont pas des écrans **VISIBLE**. Le parcours mobile/dark propre à ce rôle et les actions finales restent **NON TESTÉ** sauf preuve explicite du registre UI. Le nombre de captures d’accueil ne mesure pas un nombre de workflows accomplis.

## 6. Bugs et incohérences

AC-02 TESTÉ IT non juriste et validation pendant gel/hors phase. Analyse retournée et version de norme non liée : CODE, à tester avant gravité définitive.

Les identifiants AC renvoient à `07_CONSOLIDATION/ANOMALIES_CONSOLIDEES.md`, qui fixe preuve, étapes exactes, gravité P0-P3 et confiance. Une piste **CODE** ou **NON TESTÉ** ne devient jamais un dysfonctionnement exécuté par déduction.

## 7. Permissions

Le double contrôle ST interdit de confirmer son propre avis. Cette bonne séparation ne protège pas automatiquement l’ancienne API normative plus large.

Contrôles réalisés uniquement sur identités et données fictives ; aucune habilitation réelle créée, aucune permission contournée. Les droits de lecture et d’écriture sont distingués.

## 8. Expérience utilisateur

Le métier juridique est bien plus outillé que dans les extraits initiaux. Le risque prioritaire porte sur les voies normatives concurrentes, pas une prétendue absence de réserves partout.

| Cas professionnel | Couverture exacte |
|---|---|
| Normal | Fonctions et segments **CODE/TESTÉ** cités §3 et §6 ; travail quotidien intégral **NON TESTÉ**. |
| Incomplet / donnée manquante | Contrôles lus et suites ciblées quand citées ; scénario complet propre au rôle **NON TESTÉ** si aucun test nommé. |
| Opération interdite | Refus légitimes décrits §7 ; seules sondes nommées prouvent une exécution. |
| Erreur plausible | Anomalies §6 ; gravité de la conséquence limitée à la preuve conservée. |
| Retour / correction | Voies décrites §3-6 ; ne pas inférer qu’un avis disparu d’une file est supprimé ou qu’une reprise est disponible. |

Lisibilité, accessibilité et performance réelles sont limitées aux captures/observations listées dans le transversal UI/UX ; aucune mesure de charge ou réseau externe.

## 9. Recommandations

Fermer l’écart de permission de validate-ctc ; rattacher avis et version ; conserver les analyses soumises avant retour ; vérifier les accès au journal sans supprimer le contrôle croisé.

Recommandations uniquement : aucune correction de production dans ce mandat d’audit.

## 10. Verdict individuel

**Partiellement fonctionnel.** Le socle identifié permet des opérations ciblées, mais les limites fonctionnelles, de parcours ou de contrôle décrites empêchent un verdict global « Fonctionnel et vérifié ». Les preuves dynamiques sont celles du directeur ; les scénarios non exécutés restent **NON TESTÉ**. Le rapport général précise la couverture globale et les réserves.

## Complément final du directeur — 25 novembre 2026

**TESTÉ**, campagne du 23/11 : accueil `expert_juridique` chargé avecHTTP200 et URL `/ctc/` sur compte fictif, desktop et mobile ; aucune erreurJS ni débordement horizontal détecté dans ces vues. **VISIBLE** seulement pour les captures personnellement inspectées ; le manifeste de capture ne remplace pas une inspection de chaque détail. Preuves : [manifeste19profils](../06_PREUVES/RESULTATS_TESTS/ui_19_roles.json), [capturedesktop](../06_PREUVES/CAPTURES/06_expert_juridique_desktop.png), [capturemobile](../06_PREUVES/CAPTURES/06_expert_juridique_mobile.png). Ceci ne recettait pas les cinq cas métier complets.

**TESTÉ** : vue `legal` du poste fictif ST13, bascule sombre et capturemobile ; aucun débordement mesuré. [Résultatfocus](../06_PREUVES/RESULTATS_TESTS/ui_focus.json). Ce poste ST ne doit pas être confondu avec le numéro de mission.
