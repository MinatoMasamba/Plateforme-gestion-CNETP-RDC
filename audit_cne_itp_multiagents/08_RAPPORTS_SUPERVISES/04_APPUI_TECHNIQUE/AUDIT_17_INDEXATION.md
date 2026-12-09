# AUDIT 17 — Opérateur de saisie (`operateur_saisie`)

Audit spécialisé du 23/11/2026. Inspection indépendante CODE ; aucun test exécuté par cet auditeur, aucun rendu navigateur personnel. Les résultats TESTÉ ci-dessous sont attribués au directeur et à ses fichiers de preuve, dont le contenu a été relu. Aucun code applicatif modifié.

## 1. Identification

Mission 17, pôle historique Bureau d'appui technique et numérique. Correspondance actuelle ST v3 : poste ST-V3-11 Gestionnaire GED, pôle ST-P2 ; le chef documentaire est ST-V3-10. Ces numéros ne sont pas ceux des 19 missions ni ceux du référentiel Phoenix de 24 postes. Sources CODE : `apps/governance/st_matrix.py:27`, `apps/governance/st_ged.py:24-40`.

Modules étudiés : services `st_ged.py`, `st_admin.py`, modèles `st_ged_models.py`/`st_admin_models.py`, `st_files.py`, API `api/v1/st_ged_views.py`, `AdminBase`, JS `templates/static/js/ged-workspace.js`, shell CTC, tests GED. Circuit traité par GED : LEGACY, même lorsque l'acteur possède un mandat ST v3.

## 2. Mission professionnelle

Le Guide du formateur V3 du 29/10/2026, G17 p42, demande de contrôler réception, référence, titre, lisibilité, ordre, annexes, doublon et format ; de signaler une incomplétude ; de finaliser l'indexation sans valider l'entrée. Le contrôle préalable du chef documentaire est un ajout constaté dans le code actuel, à distinguer du raccourci pédagogique « remettre au coordonnateur ».

L'opérateur prépare fichier et métadonnées documentaires ; le chef autorise le code et confirme la dernière version ; le coordonnateur habilité valide l'introduction. Une entrée indexée ne vaut ni validation scientifique ni adoption.

## 3. Fonctionnalités constatées

| Fonction | Qualification et preuve |
|---|---|
| File des dossiers reçus sans rapport, puis attente de rapport explicite ; dossiers déjà indexés par l'auteur | CODE `st_ged.py:35-40`, `api/v1/st_ged_views.py:118-149`. TESTÉ directeur : tests de file `tests/test_st_ged.py:337-368` inclus dans suite ciblée |
| Catalogue de lecture de tous les dossiers LEGACY reçus, distinct de la file d'écriture | CODE `st_ged.py:43-51` |
| Blocages : réception, rapport réel stocké, origine SC/GT, SC confirmée, code autorisé, anomalie ouverte | CODE `st_ged.py:109-127` ; tests `test_actual_report_required_even_with_legacy_reference`, `test_no_invented_code_or_authorization_by_post11` |
| Fichier privé PDF/PNG/JPG, inspection, empreinte recontrôlée à l'indexation et confirmation | CODE `st_files.py:10-60`, `st_ged.py:158-175,218-224,266-271` |
| Métadonnées documentaires propres à chaque version, originales de la norme/réception conservées | CODE `st_ged.py:194-244`. TESTÉ directeur : `tests/test_st_ged.py:111-145` dans suite ciblée |
| Verrou et conflit de version ; code et source liés au dossier ; source de l'opérateur propre | CODE `st_ged.py:182-187,220-223` |
| Versions successives immuables, restauration créant une nouvelle version avec motif | CODE `st_ged_models.py:32-54`, `st_ged.py:228-244` |
| Décision CONFIRMED/RETURNED du chef sur dernière version, commentaire requis et décision unique | CODE `st_ged.py:255-278` |
| Retour pour correction sans effacer la précédente décision | CODE `tests/test_st_ged.py:306-314` ; TESTÉ directeur dans suite ciblée |
| Notification du chef après indexation puis auteur/coordination après confirmation | CODE `st_ged.py:251,275-277` |
| Trois versions GED, confirmation et introduction coordonnateur ; examens initialisés | TESTÉ directeur : `06_PREUVES/RESULTATS_TESTS/sondes_audit.py`, `test_three_ged_versions_and_intake` ; log `contre_verifications.log`, 10 sondes réussies |

La suite ciblée du directeur termine à 139 réussites/1 échec ; l'échec concerne le périmètre de signature d'un PV administratif, pas les assertions GED. Source : `06_PREUVES/RESULTATS_TESTS/suite_ciblee.log` et XML associé. Ce résultat ne certifie pas le parcours navigateur ni tous les besoins documentaires.

## 4. Fonctionnalités manquantes

| Besoin et source | Attendu | Actuel et preuve | Conséquence |
|---|---|---|---|
| Contrôle des annexes, Guide G17 p42 | Identifier les annexes attendues et reçues | INDISPONIBLE comme type documentaire dédié : réception PROJECT/VOTE/REPORT seulement (`st_admin_models.py:33`), source unique par entrée (`st_ged_models.py:38-39`) | Le contrôle humain peut lire un PDF composé, mais pas constater une annexe typée/versionnée séparément |
| Distinguer registre de vote et PV_SC, scénario demandé par l'utilisateur | Identifier chaque pièce, sans assimiler vote et PV | CODE `process_data.pv_present` repose seulement sur VOTE (`st_ged_views.py:138`) ; aucun type PV_SC dans réception | INDISPONIBLE comme distinction typée ; deux fichiers VOTE peuvent exister, donc « deux fichiers impossibles » serait faux |
| Bordereau, Guide G03 p28 et scénario utilisateur | Référence/pièce identifiable | Aucun type bordereau dans réception/GED examinées ; accusé administratif distinct | À ARBITRER pour le schéma attendu ; un document combiné ou texte d'observation ne remplace pas une référence structurée |
| Vote lisible pendant indexation | Voir pourcentage déjà validé à réception | API GED expose vote_date mais pas vote_percentage (`st_ged_views.py:134-138`) | CODE : lecture supplémentaire via réception nécessaire ; contrôle du seuil existe en amont, pas un défaut d'absence globale |
| Repérer un doublon, Guide G17 p42 | Distinguer même fichier réutilisé et nouvelle version légitime | Hash conservé, mais aucune alerte identique dans `index` (`st_ged.py:181-252`) | À ARBITRER : avertissement utile ; interdire toutes versions identiques serait une règle nouvelle |

La concordance obligatoire des libellés documentaires avec les FK n'est pas une exigence établie : les tests actuels demandent expressément des corrections documentaires sans modifier les originaux. L'absence d'une égalité forcée n'est donc pas classée comme bug.

## 5. Problèmes d'interface

CODE seulement, aucun VISIBLE obtenu par cet agent.

- La case « PV consulté » dépend de l'existence de VOTE, pas d'un PV_SC identifié (`st_ged_views.py:138`, `ged-workspace.js:190-192`). `eligibility()` ne lit pas cette case et la soumission ne l'envoie pas (`ged-workspace.js:65-75,848`). Le booléen `verified` est, lui, contrôlé serveur. Risque de confondre checklist locale et preuve enregistrée.
- Deux notions de version coexistent : libellé de la pièce et numéro interne de la nouvelle version. Le premier est initialisé depuis la version précédente, le second depuis `next_version` (`ged-workspace.js:188,224`). À clarifier à l'écran avant de conclure à une version erronée : « V03 papier » est une valeur métier volontairement testée.
- Les avertissements de conformité peuvent signaler comme doublon un code réutilisé normalement entre versions (A17-02).
- Les vues indexation/GED/versions sont réellement raccordées au shell (`templates/ctc/app/app.html:155-172`), contrairement aux anciens widgets analytiques orphelins. Leur utilisabilité quotidienne reste NON TESTÉ en navigateur dans cette mission.

## 6. Bugs et incohérences

| ID | Module, attendu et observé | Reproduction et preuve | Gravité / confiance |
|---|---|---|---|
| A17-01 | Les métadonnées de codes devraient exiger le lecteur GED habilité ; `code_lookup` et `code_check` n'appellent aucun `actor()` | Compte authentifié sans mandat GED : GET `/api/v1/st/ged/code-lookup/?code=<code fictif connu>` ; le code prédit référence, SC, auteur et source. `st_ged_views.py:361-381`, `st_admin_views.py:33-34`. CODE, NON TESTÉ, ne pas annoncer fuite réelle constatée | P2 / élevé sur absence de garde ; portée à confirmer |
| A17-02 | Un code documentaire valide partagé entre versions ne devrait pas être compté comme doublon inter-dossiers | Créer trois versions sous le même code puis lire statistics : `len(entries)-len(code_ids distincts)` vaut deux ; `reference_unique` devient faux. `st_ged.py:630-646`. CODE, calcul déduit mais résultat API NON TESTÉ | P2 / élevé |
| A17-03 | Vérification de PV affichée sans objet PV_SC ni preuve de cochage enregistrée | Ouvrir fiche VOTE présente, cocher PV puis indexer ; inspecter payload/entrée. JS `190-192,848` et API `138`. CODE, NON TESTÉ | P2 / moyen, exigence de preuve à arbitrer |
| A17-04 | Résilience documentaire : source/rapport sont recontrôlés, PROJECT/VOTE ne le sont pas lors de l'indexation | Sur jeu isolé seulement, rendre le fichier VOTE inaccessible après réception puis indexer : `blockers` ne vérifie que REPORT (`109-127`) et `index` source/rapport (`218-224`). CODE, NON TESTÉ | P2 / moyen ; scénario de stockage défaillant, pas contournement métier normal |

Points écartés du rapport ancien : dossier sans rapport invisible (faux pour la file actuelle), divergence des métadonnées automatiquement fautive (contrat contraire), statut « indexation terminée » valant introduction (la séparation est explicite), impossibilité de déposer deux fichiers VOTE (pas de contrainte d'unicité par type). L'ouverture historique par `CTCMembership` et les règles v3 distinctes doivent être documentées ; leur coexistence ne suffit pas à prouver une escalade.

## 7. Permissions

CODE : `actor()` exige mandat actif puis poste autorisé ; lecteurs 01–05/10/11, écrivains 10/11, chef 10 seulement (`st_ged.py:24-32`). L'opérateur ne peut autoriser un code, confirmer ni valider l'introduction. Ce sont des refus légitimes. Le fichier utilisé par poste11 doit lui appartenir (`222-223`), la création est close après introduction (`130-135`). Un conflit de révision est légitime et ne signifie pas perte de dossier.

Lecture du document final : `document_readable` différencie chef, auteur et périmètre dossier (`69-75`). Route de téléchargement de source préparatoire : basée sur `processes()` (`st_ged_views.py:334-354`), donc plus large que contrôle d'auteur dans certains cas ; interdiction inter-auteurs non établie pour toutes préparations communes. À ARBITRER et NON TESTÉ avant de conclure à une fuite. Cache-Control privé est explicite (`343`).

## 8. Expérience utilisateur

La file explique les blocages, garde les dossiers visibles en attente du rapport, propose versions/retour/confirmation et conserve les originaux : éléments adaptés au travail quotidien. Le risque professionnel principal est la confusion entre preuve de vote et PV_SC, entre libellé documentaire et numéro interne, et entre anomalie réelle et alerte de doublon de code légitime.

| Cas obligatoire | Couverture réelle |
|---|---|
| Normal : trois versions, confirmation, introduction | TESTÉ directeur ; scénario synthétique et voie réception, pas parcours complet expert→publication |
| Incomplet : rapport absent malgré référence libre | TESTÉ directeur dans suite GED ; refus prévu |
| Interdit : opérateur autorise code / confirme | TESTÉ directeur dans suite GED ; refus prévu |
| Erreur plausible : révision obsolète / empreinte altérée | TESTÉ directeur dans suite GED ciblée ; navigateur NON TESTÉ |
| Retour/correction : chef RETURNED puis nouvelle version | TESTÉ directeur dans suite GED ; décision précédente conservée |

Scénario complet demandé : la sonde produit trois versions et une preuve VOTE générique plus REPORT ; elle ne produit pas un registre détaillé, un PV_SC identifié et des annexes séparées. Cette partie reste NON TESTÉ et insuffisamment représentée, même si l'indexation nominale est prouvée.

## 9. Recommandations

1. Contre-tester A17-01 sur compte fictif sans mandat ; protéger les recherches de codes par les droits et le périmètre retenus.
2. Calculer les doublons entre dossiers distincts, puis tester trois versions légitimes sous un code unique (A17-02).
3. Clarifier « preuve de vote » et « PV_SC » ; définir les pièces attendues et types d'annexes/bordereau avec la gouvernance, sans inventer une nomenclature officielle.
4. Distinguer corrections documentaires et rattachements institutionnels ; afficher les différences utiles sans interdire une correction volontairement autorisée.
5. Recetter UI bureau/mobile du vrai poste ST-V3-11 : dossier sans rapport, rapport réel, préparation, confirmation, retour, reprise et conflit ; garder les preuves de lecture et d'écriture séparées.
6. Définir un contrôle d'intégrité des pièces administratives avant confirmation si ce niveau est requis ; ne pas répéter sans raison la décision administrative de réception.

## 10. Verdict individuel

**Fonctionnel avec réserves.** Le parcours GED de trois versions jusqu'à introduction est TESTÉ par le directeur sur données fictives. Les tests ciblés soutiennent les contrôles de complétude, versions, intégrité et séparation des responsabilités. Le scénario professionnel documentaire complet reste limité par la distinction non typée vote/PV_SC/annexes et par l'absence de recette visuelle personnelle. A17-01 et A17-02 demandent contre-vérification centrale avant consolidation définitive. Aucun verdict de disponibilité de production n'est émis.
