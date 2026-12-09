# AUDIT 17 — Opérateur de saisie (`operateur_saisie`)

Révision indépendante supervisée Codex, 23/11/2026, dépôt e610a29d. Investigation initiale : sous-agent spécialisé audit17, réellement exécuté ; contre-vérifications et réécriture finale : directeur. Cette version remplace, pour CETTE mission, les copies sujettes aux écritures concurrentes de l’autre session. Aucun correctif applicatif.

## 1. Identification

Mission 17 ; poste : Opérateur de saisie ; sous-rôle historique : `operateur_saisie` ; pôle historique : Bureau d’appui technique et numérique. Ce numéro n’est ni un numéro de poste ST v3 ni une habilitation Phoenix. Modules et preuves : apps/governance/st_ged.py:35-40,109-136,181-276,627-646 ; api/v1/st_ged_views.py:361-381 ; tests/test_st_ged.py:111-145.

## 2. Mission professionnelle

Indexer un dossier reçu, conserver ses versions et ses pièces et soumettre la dernière indexation au chef ; ne pas valider l’introduction.

Source pédagogique : Guide du formateur CNE-ITP V3, 29/10/2026, fiche G17, p.42. Les responsabilités institutionnelles et toute attribution effective restent soumises au référentiel/mandat confirmé. Le guide est un support de formation, pas une preuve de recette.

## 3. Fonctionnalités constatées

**CODE** : File reçus sans rapport avec blocages explicites ; codes autorisés ; PDF/images, hash et stockage privé ; versions GED ; confirmation/retour ; métadonnées documentaires corrigibles sans écraser les origines.

**TESTÉ** uniquement pour les opérations expressément attribuées au directeur ci-dessous et aux logs de `06_PREUVES/RESULTATS_TESTS/`. L’existence d’un test non exécuté ou d’un bouton dans un gabarit ne reçoit pas ce niveau. **VISIBLE** seulement si la capture authentifiée figure au registre final UI et a été inspectée ; aucun rendu propre au sous-agent revendiqué.

## 4. Fonctionnalités manquantes

| Besoin professionnel | Source et attendu | Comportement actuel / preuve | Conséquence |
|---|---|---|---|
| Contrôle d’accès uniforme des recherches de code ; statistiques conformes aux versions ; distinction PV_SC/registre/annexes quand exigée. | Guide du formateur CNE-ITP V3, 29/10/2026, fiche G17, p.42 et contrats produit ci-dessous ; exigences nouvelles **À ARBITRER** | **CODE** : code-lookup expose des métadonnées à un authentifié non ST ; trois versions licites comptent deux doublons. Plusieurs pièces VOTE sont possibles, mais leur nature PV_SC/registre n’est pas structurée. Sources : apps/governance/st_ged.py:35-40,109-136,181-276,627-646 ; api/v1/st_ged_views.py:361-381 ; tests/test_st_ged.py:111-145. | Le titulaire doit recourir à une voie alternative ou attend une fonction non recettée ; aucune disponibilité complète déduite. |

Une absence de module, un défaut d’un module existant et un besoin nouveau restent séparés dans la consolidation.

## 5. Problèmes d’interface

**CODE** : Le flux GED possède de vrais contrôles et retours. Divergences documentaires sont volontairement conservées/testées : ne pas les transformer en bug automatique.

Les anciens composants orphelins ne sont pas des écrans **VISIBLE**. Le parcours mobile/dark propre à ce rôle et les actions finales restent **NON TESTÉ** sauf preuve explicite du registre UI. Le nombre de captures d’accueil ne mesure pas un nombre de workflows accomplis.

## 6. Bugs et incohérences

AC-14 et AC-15 TESTÉS (sondes GED). Segment 3versions→confirmation→introduction TESTÉ ; PV_SC/registre typés et parcours amont complet NON TESTÉS.

Les identifiants AC renvoient à `07_CONSOLIDATION/ANOMALIES_CONSOLIDEES.md`, qui fixe preuve, étapes exactes, gravité P0-P3 et confiance. Une piste **CODE** ou **NON TESTÉ** ne devient jamais un dysfonctionnement exécuté par déduction.

## 7. Permissions

Rôle GED exigé sur liste/écritures, confirmation chef distincte du poste11 ; recherche code insuffisamment protégée. Introduction coordonnateur distincte et réellement testée.

Contrôles réalisés uniquement sur identités et données fictives ; aucune habilitation réelle créée, aucune permission contournée. Les droits de lecture et d’écriture sont distingués.

## 8. Expérience utilisateur

Le flux GED possède de vrais contrôles et retours. Divergences documentaires sont volontairement conservées/testées : ne pas les transformer en bug automatique.

| Cas professionnel | Couverture exacte |
|---|---|
| Normal | Fonctions et segments **CODE/TESTÉ** cités §3 et §6 ; travail quotidien intégral **NON TESTÉ**. |
| Incomplet / donnée manquante | Contrôles lus et suites ciblées quand citées ; scénario complet propre au rôle **NON TESTÉ** si aucun test nommé. |
| Opération interdite | Refus légitimes décrits §7 ; seules sondes nommées prouvent une exécution. |
| Erreur plausible | Anomalies §6 ; gravité de la conséquence limitée à la preuve conservée. |
| Retour / correction | Voies décrites §3-6 ; ne pas inférer qu’un avis disparu d’une file est supprimé ou qu’une reprise est disponible. |

Lisibilité, accessibilité et performance réelles sont limitées aux captures/observations listées dans le transversal UI/UX ; aucune mesure de charge ou réseau externe.

## 9. Recommandations

Appliquer actor/périmètre aux recherches ; calculer doublons entre dossiers plutôt qu’entre versions ; clarifier checklist PV et types de pièces selon exigences validées.

Recommandations uniquement : aucune correction de production dans ce mandat d’audit.

## 10. Verdict individuel

**Fonctionnel avec réserves.** Le socle identifié permet des opérations ciblées, mais les limites fonctionnelles, de parcours ou de contrôle décrites empêchent un verdict global « Fonctionnel et vérifié ». Les preuves dynamiques sont celles du directeur ; les scénarios non exécutés restent **NON TESTÉ**. Le rapport général précise la couverture globale et les réserves.

## Complément final du directeur — 25 novembre 2026

**TESTÉ**, campagne du 23/11 : accueil `operateur_saisie` chargé avecHTTP200 et URL `/ctc/` sur compte fictif, desktop et mobile ; aucune erreurJS ni débordement horizontal détecté dans ces vues. **VISIBLE** seulement pour les captures personnellement inspectées ; le manifeste de capture ne remplace pas une inspection de chaque détail. Preuves : [manifeste19profils](../06_PREUVES/RESULTATS_TESTS/ui_19_roles.json), [capturedesktop](../06_PREUVES/CAPTURES/17_operateur_saisie_desktop.png), [capturemobile](../06_PREUVES/CAPTURES/17_operateur_saisie_mobile.png). Ceci ne recettait pas les cinq cas métier complets.

**TESTÉ** : vue `indexation` du poste fictif ST11, bascule sombre et capturemobile ; aucun débordement mesuré. [Résultatfocus](../06_PREUVES/RESULTATS_TESTS/ui_focus.json). Ce poste ST ne doit pas être confondu avec le numéro de mission.

**TESTÉ**, second scénario : trois sources PDF de contenus différents et trois SHA256 distincts, registre_vote.pdf et pv_sc.pdf conservés dans deux pièces VOTE, puis confirmation de la dernière version et introduction en MULTI_REVIEW. [XML](../06_PREUVES/RESULTATS_TESTS/dossier_pedagogique.xml). Le typeANNEXE est refusé ; aucun voteSC applicatif calculé ni PV_SC typé certifié. La première sonde réutilisait une même source : les deux essais sont distingués.
