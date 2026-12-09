# AUDIT 11 — Gestionnaire administratif et financier (`gaf`)

Révision indépendante supervisée Codex, 23/11/2026, dépôt e610a29d. Investigation initiale : sous-agent spécialisé audit11, réellement exécuté ; contre-vérifications et réécriture finale : directeur. Cette version remplace, pour CETTE mission, les copies sujettes aux écritures concurrentes de l’autre session. Aucun correctif applicatif.

## 1. Identification

Mission 11 ; poste : Gestionnaire administratif et financier ; sous-rôle historique : `gaf` ; pôle historique : Logistique, communication et relations extérieures. Ce numéro n’est ni un numéro de poste ST v3 ni une habilitation Phoenix. Modules et preuves : apps/governance/st_operations.py:143-224 ; api/v1/st_views.py:132-153 ; api/v1/payments/views.py:27 ; templates/ctc/app/app.html:240-242 ; components/financial_module.html:22-73,113-122.

## 2. Mission professionnelle

Préparer écritures et états financiers, justifier les montants et soumettre au contrôle indépendant prévu par le régime ST.

Source pédagogique : Guide du formateur CNE-ITP V3, 29/10/2026, fiche G11, p.36. Les responsabilités institutionnelles et toute attribution effective restent soumises au référentiel/mandat confirmé. Le guide est un support de formation, pas une preuve de recette.

## 3. Fonctionnalités constatées

**CODE** : Backend FINANCE versionné/confirmé ; finance-summary ; API payments avec IsSTFinance ; reporting S-GAF sous habilitation distincte ; module financial réellement inclus.

**TESTÉ** uniquement pour les opérations expressément attribuées au directeur ci-dessous et aux logs de `06_PREUVES/RESULTATS_TESTS/`. L’existence d’un test non exécuté ou d’un bouton dans un gabarit ne reçoit pas ce niveau. **VISIBLE** seulement si la capture authentifiée figure au registre final UI et a été inspectée ; aucun rendu propre au sous-agent revendiqué.

## 4. Fonctionnalités manquantes

| Besoin professionnel | Source et attendu | Comportement actuel / preuve | Conséquence |
|---|---|---|---|
| Un écran branché sur les écritures et la synthèse réelle, avec justificatifs retrouvables et actions effectives. | Guide du formateur CNE-ITP V3, 29/10/2026, fiche G11, p.36 et contrats produit ci-dessous ; exigences nouvelles **À ARBITRER** | **CODE** : financial contient les montants littéraux 47 200 /12 850 /3 400 USD et des boutons non raccordés. L’ancien grand_livre est orphelin : sa visibilité n’est pas affirmée. Aucune consommation front de finance-summary retrouvée. Sources : apps/governance/st_operations.py:143-224 ; api/v1/st_views.py:132-153 ; api/v1/payments/views.py:27 ; templates/ctc/app/app.html:240-242 ; components/financial_module.html:22-73,113-122. | Le titulaire doit recourir à une voie alternative ou attend une fonction non recettée ; aucune disponibilité complète déduite. |

Une absence de module, un défaut d’un module existant et un besoin nouveau restent séparés dans la consolidation.

## 5. Problèmes d’interface

**CODE** : Des chiffres statiques sur une page de suivi peuvent être pris pour des données réelles ; leur présence dans un fichier ne suffit pas à qualifier tous les dashboards.

Les anciens composants orphelins ne sont pas des écrans **VISIBLE**. Le parcours mobile/dark propre à ce rôle et les actions finales restent **NON TESTÉ** sauf preuve explicite du registre UI. Le nombre de captures d’accueil ne mesure pas un nombre de workflows accomplis.

## 6. Bugs et incohérences

AC-11 CODE sur module actif, capture financial spécifique à produire. Backend/paiements/reporting couverts par suites ciblées/transversales, pas preuve de formulaire financier complet.

Les identifiants AC renvoient à `07_CONSOLIDATION/ANOMALIES_CONSOLIDEES.md`, qui fixe preuve, étapes exactes, gravité P0-P3 et confiance. Une piste **CODE** ou **NON TESTÉ** ne devient jamais un dysfonctionnement exécuté par déduction.

## 7. Permissions

Préparation et confirmation séparées ; refus des autres pôles légitimes. Les API payments existent avec droits financiers : ancien constat absence générale écarté.

Contrôles réalisés uniquement sur identités et données fictives ; aucune habilitation réelle créée, aucune permission contournée. Les droits de lecture et d’écriture sont distingués.

## 8. Expérience utilisateur

Des chiffres statiques sur une page de suivi peuvent être pris pour des données réelles ; leur présence dans un fichier ne suffit pas à qualifier tous les dashboards.

| Cas professionnel | Couverture exacte |
|---|---|
| Normal | Fonctions et segments **CODE/TESTÉ** cités §3 et §6 ; travail quotidien intégral **NON TESTÉ**. |
| Incomplet / donnée manquante | Contrôles lus et suites ciblées quand citées ; scénario complet propre au rôle **NON TESTÉ** si aucun test nommé. |
| Opération interdite | Refus légitimes décrits §7 ; seules sondes nommées prouvent une exécution. |
| Erreur plausible | Anomalies §6 ; gravité de la conséquence limitée à la preuve conservée. |
| Retour / correction | Voies décrites §3-6 ; ne pas inférer qu’un avis disparu d’une file est supprimé ou qu’une reprise est disponible. |

Lisibilité, accessibilité et performance réelles sont limitées aux captures/observations listées dans le transversal UI/UX ; aucune mesure de charge ou réseau externe.

## 9. Recommandations

Raccorder financial aux API réelles ; retirer les montants de démonstration non identifiés ; vérifier justificatifs et exports ; garder les habilitations reporting séparées.

Recommandations uniquement : aucune correction de production dans ce mandat d’audit.

## 10. Verdict individuel

**Partiellement fonctionnel.** Le socle identifié permet des opérations ciblées, mais les limites fonctionnelles, de parcours ou de contrôle décrites empêchent un verdict global « Fonctionnel et vérifié ». Les preuves dynamiques sont celles du directeur ; les scénarios non exécutés restent **NON TESTÉ**. Le rapport général précise la couverture globale et les réserves.

## Complément final du directeur — 25 novembre 2026

**TESTÉ**, campagne du 23/11 : accueil `gaf` chargé avecHTTP200 et URL `/ctc/` sur compte fictif, desktop et mobile ; aucune erreurJS ni débordement horizontal détecté dans ces vues. **VISIBLE** seulement pour les captures personnellement inspectées ; le manifeste de capture ne remplace pas une inspection de chaque détail. Preuves : [manifeste19profils](../06_PREUVES/RESULTATS_TESTS/ui_19_roles.json), [capturedesktop](../06_PREUVES/CAPTURES/11_gaf_desktop.png), [capturemobile](../06_PREUVES/CAPTURES/11_gaf_mobile.png). Ceci ne recettait pas les cinq cas métier complets.

**TESTÉ** : vue `financial` du poste fictif ST15, bascule sombre et capturemobile ; aucun débordement mesuré. [Résultatfocus](../06_PREUVES/RESULTATS_TESTS/ui_focus.json). Ce poste ST ne doit pas être confondu avec le numéro de mission.

**TESTÉ/VISIBLE**, directeur : budget littéral USD47,200 affiché dans la base fictive sans écritures ; clic Nouvelle ligne sans changement visible ni formulaire. [Capturefinancière](../06_PREUVES/CAPTURES/focus_ST15_financial_desktop.png), AC-11.
