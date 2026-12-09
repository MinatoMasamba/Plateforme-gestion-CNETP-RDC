# AUDIT 13 — Liaison industrielle FEC (`liaison_fec`)

Audit du 23/11/2026, révision e610a29d. Investigation personnelle en lecture seule : CODE. Aucun test ni navigateur exécuté par cet agent. Les contre-tests explicitement indiqués TESTÉ proviennent du directeur et sont conservés dans `06_PREUVES/RESULTATS_TESTS/`. Aucune qualification VISIBLE n'est déduite de la lecture d'un gabarit ou d'une capture historique.

## 1. Identification

- Mission 13, liaison industrielle FEC, sous-rôle historique `liaison_fec`, pôle historique Logistique, communication et relations extérieures (`web/ctc_views.py:69-71,91`). Le numéro de mission n'est pas un numéro de poste institutionnel.
- `INDUSTRIAL` est résolu en `liaison_fec` ; un mandat ST actif peut primer sur l'adhésion historique (`web/ctc_views.py:129-146`). La capacité déclarée est `can_cadrage_industriel` (`web/ctc_views.py:338`).
- Trois référentiels séparés : 19 sous-rôles historiques, 19 postes nominatifs ST v3, 24 postes du référentiel Phoenix. `liaison_fec` est absent des lignes `POSTS` ST v3, mais possède un alias de pôle `ST` (`apps/governance/st_matrix.py:15-40`). Cet alias ne crée ni poste, ni compte, ni mandat. Correspondance institutionnelle : À ARBITRER.
- Modules examinés : `IndustrialConsultation`, `CTCIndustrialActionView`, `CTCTransmitPilotageView`, initialisation des examens, assignations et lecteur CTC, ancien widget industriel, ancien hub documentaire, widget de lecture Pilotage et audit automatique.

## 2. Mission professionnelle

Le Guide du formateur CNE-ITP V3 du 29/10/2026, G13 p.38, attend : consulter une consultation attribuée après examens, vérifier phase/assignation/contenu, enregistrer une décision motivée, remettre l'avis à la coordination puis relire la décision et sa date. La FEC ne transmet pas elle-même au Pilotage. E07 p.18 exige qu'une copie refusée ne soit pas transmise et demande expressément de tester le refus après une ancienne acceptation. Le guide est une référence pédagogique ; il ne crée aucune habilitation.

## 3. Fonctionnalités constatées

| Fonction | Qualification et preuve |
|---|---|
| Création d'une consultation unique par norme, expert optionnel, avis textuel, liste d'entreprises et faisabilité marché prévues au modèle | CODE — `apps/validation/models.py:145-156` |
| Initialisation de la consultation lors des examens, affectation au premier membre `INDUSTRIAL` par ID, notification si affectation créée/complétée | CODE — `web/ctc_views.py:164-190` ; attribution effectuée avant la phase industrielle, pas une preuve de réception au bon moment |
| Dossiers du rôle filtrés à l'étape `INDUSTRIAL` et consultations en attente de l'expert présentes dans les assignations | CODE — `web/ctc_views.py:432,459-470,618-638` |
| Endpoint décision APPROVED/REJECTED avec avis, date de fin, contrôle du rôle et de l'expert assigné | CODE — `web/ctc_views.py:1297-1336`, route `web/urls.py:221` |
| Acceptation positionnant `industrial_completed_at` | CODE — `web/ctc_views.py:1327-1329` ; TESTÉ directeur, première étape de `test_fec_reject_after_approve_still_transmits` dans `sondes_audit.py:58-72` |
| Transmission réservée à la coordination, contrôle d'étape et de deux indicateurs de complétude ; sortie et transition macro vers PILOTAGE_REVIEW | CODE — `web/ctc_views.py:1339-1391`, `apps/governance/models.py:894-903` |
| Notifications président/rapporteur du Pilotage lors de la transmission | CODE — `web/ctc_views.py:1371-1384` ; délivrance externe NON TESTÉ |
| Conservation des changements d'avis dans l'audit sous contexte requête LEGACY | CODE — `apps/core/ctc_audit.py:19-29,44-61,124-140` ; `AuditTextChange` conserve ancien/nouveau `fec_feedback`, donc pas de perte générale démontrée |
| Affichage de consultations dans un widget Pilotage filtré sur l'expert du compte | CODE — `web/pilotage_views.py:972-977`, `templates/pilotage/composants/widget_avis_secteur_prive.html:8-15` ; disponibilité pour les destinataires de chaque dossier NON TESTÉ |

## 4. Fonctionnalités manquantes

| Besoin et source | Attendu | Actuel et preuve | Conséquence |
|---|---|---|---|
| Rendre l'avis, Guide G13 p.38 | Point d'entrée d'écriture depuis la consultation | Ancien formulaire présent dans `templates/ctc/composants/livre_cadrage_industriel.html:9-18,36-64`, mais aucun include ni autre appel de sa route retrouvé dans les templates actuels ; tableau de bord refait `templates/ctc/app/components/dashboard_module.html:1-20`. L'assignation ouvre le lecteur (`web/ctc_views.py:634`, `assignations_view.html:81-85`), qui est explicitement sans édition (`web/ctc_views.py:1602-1608`). INDISPONIBLE dans les points d'entrée étudiés ; rendu actuel NON TESTÉ par cet agent. | Parcours professionnel interrompu malgré endpoint existant. |
| Relire son avis et sa date, Guide G13 p.38 | Décisions prises accessibles dans un historique métier | La liste d'assignations ne garde que PENDING/ASSIGNED/IN_REVIEW (`web/ctc_views.py:465-470`) ; lecteur n'injecte pas la consultation (`web/ctc_views.py:1659-1667`). Audit générique existant, mais parcours de relecture FEC non retrouvé. CODE. | Difficulté à vérifier le résultat après décision et à reprendre un refus. |
| Motiver la décision, Guide G13 p.38 | Avis motivé enregistré | `feedback` vide accepté et sauvegardé (`web/ctc_views.py:1319,1323-1326`). CODE ; avis vide NON TESTÉ. | Preuve métier insuffisante possible. |
| Structurer les entreprises consultées et la faisabilité, champs du produit | Saisir les champs déjà prévus | `companies_consulted` et `market_feasible` présents au modèle, aucune écriture retrouvée dans le circuit CTC ; ancien formulaire n'offre qu'un texte (`apps/validation/models.py:153-154`, `livre_cadrage_industriel.html:12`). CODE. | Synthèse industrielle peu exploitable ; forme obligatoire À ARBITRER. |
| Traiter les réserves et organiser la reprise | Suite explicite à un refus motivé | REJECTED existe, mais pas de relance/retour d'étape/notification coordination dans cette vue (`web/ctc_views.py:1318-1336`). Réserves possibles dans le texte ; statut spécifique « sous réserves » non exigé par G13. CODE / À ARBITRER. | Coordination doit déterminer la suite hors du parcours étudié. |

## 5. Problèmes d'interface

- Le formulaire industriel et le hub documentaire sont orphelins dans les recherches actuelles : les décrire comme des écrans affichés serait un faux positif. Le problème établi CODE est leur raccordement absent, à confirmer dans le navigateur du directeur.
- « Ouvrir le dossier » est choisi dès que `detail_url` existe ; le bouton « Traiter » et son ancre ne sont alors pas utilisés (`templates/ctc/app/components/assignations_view.html:81-85,103-111`). Le lecteur présente le texte et les versions sans formulaire FEC (`web/ctc_views.py:1602-1608,1659-1667`).
- L'ancien formulaire ferait apparaître les consultations de `my_pending_reviews` sans filtrer leur étape. Si réintégré tel quel, une consultation attribuée tôt provoquerait un refus serveur 404 avant INDUSTRIAL ; son JS attend du JSON (`livre_cadrage_industriel.html:8-18,48-50`, `web/ctc_views.py:1317`). Risque CODE dans un composant dormant, pas dysfonctionnement actuellement visible.
- Le widget Pilotage affiche référence, titre et statut, sans avis textuel (`widget_avis_secteur_prive.html:8-13`). Son filtre par expert ne prouve pas qu'il est toujours vide : un compte peut cumuler des positions. Couverture pour président/rapporteur NON TESTÉ.

## 6. Bugs et incohérences

### A13-01 — Transmission après refus postérieur à une acceptation

- Gravité **P1**, confiance **élevée**, **TESTÉ par le directeur**.
- Attendu : E07 p.18, pas de transmission du dossier refusé.
- Observé : APPROVED puis REJECTED retourne deux HTTP200 ; l'ancienne date industrielle subsiste ; la coordination obtient HTTP200 et le dossier passe SIGNED_OUT malgré la consultation REJECTED.
- Cause CODE : refus n'efface pas `industrial_completed_at` (`web/ctc_views.py:1323-1329`) ; transmission contrôle cette date sans relire `IndustrialConsultation.status` (`web/ctc_views.py:1363-1370`).
- Reproduction isolée et assertions : `06_PREUVES/RESULTATS_TESTS/sondes_audit.py:58-72`, `contre_verifications.log` (10 sondes réussies au total). Ces réussites attestent les comportements observés, pas la conformité. Aucun essai sur dossier officiel.

### A13-02 — Point d'entrée décisionnel non raccordé

- Gravité **P1**, confiance **moyenne**, **CODE** ; navigateur à contre-vérifier.
- Attendu : G13 p.38, ouvrir sa consultation et enregistrer la décision.
- Observé : formulaire orphelin, assignation vers lecteur seul ; aucun autre appel applicatif à `/ctc/consultation-industrielle/` retrouvé dans les surfaces étudiées.
- Reproduction attendue : se connecter comme liaison FEC avec consultation attribuée en INDUSTRIAL, ouvrir l'assignation puis chercher une action décisionnelle. Pas exécutée par cet agent.
- Preuves : fichiers et lignes §4–5. Le retrait d'un include ne prouve pas à lui seul le périmètre exact d'une version déployée : rapport limité au HEAD étudié.

### A13-03 — Renvoi SC compatible avec transmission ultérieure

- Gravité **P1**, confiance **élevée**, **TESTÉ par le directeur** ; anomalie transversale coordination, à dédupliquer avec audit01.
- Observé : renvoi puis transmission HTTP200 ; `returned_to_sc_at` et `signed_out_at` coexistent. La vue de transmission ne vérifie pas le renvoi (`web/ctc_views.py:1357-1370`).
- Reproduction : `sondes_audit.py:75-82`, même log central. Scénario construit avec indicateurs de complétude déjà présents ; il ne prouve pas l'ensemble du parcours amont.

### A13-04 — Refus sans motivation et reprise métier non raccordée

- Gravité **P2**, confiance **élevée** pour acceptation de texte vide en lecture CODE ; effet utilisateur **NON TESTÉ**.
- Attendu : décision motivée et relecture G13 p.38. Observé : absence de validation du texte (`web/ctc_views.py:1319-1326`) ; décision sort des assignations sans historique FEC dédié retrouvé (`web/ctc_views.py:465-470`).
- Ne pas confondre absence de relecture métier et perte d'historique : `AuditTextChange` conserve les changements sous les conditions décrites §3.

### A13-05 — Consultation sans responsable si poste absent

- Gravité **P2**, confiance **moyenne**, **CODE**, dépend des données.
- Initialisation autorise `expert=None` si aucun membre INDUSTRIAL éligible (`web/ctc_views.py:164-180`). Décision exige la consultation de l'expert connecté (`web/ctc_views.py:1316`). Aucun parcours de réattribution identifié dans les vues étudiées ; un appel d'initialisation ultérieur peut toutefois compléter une attribution vide, donc ne pas conclure à une impossibilité définitive.
- Reproduction proposée : initier dossier sans acteur INDUSTRIAL, ajouter ensuite l'acteur et vérifier comment il récupère la consultation. NON TESTÉ.

L'état `all_reviews_completed` potentiellement périmé après modification d'un autre examen est traité par les audits planification/scientifique et le directeur : il n'est pas recompté ici comme anomalie FEC distincte. Concurrence, absence de contrôle explicite `circuit_version` et reprise après échec macro restent NON TESTÉ ; aucune exposition de données Phoenix n'est déclarée démontrée sur cette seule lecture.

## 7. Permissions

- Décision : connexion, gel plateforme 423, expert, appartenance CTC ou mandat ST, sous-rôle FEC, objet attribué à cet expert et étape INDUSTRIAL (`web/ctc_views.py:1297-1321`). Les refus aux autres sous-rôles et hors étape sont légitimes.
- Transmission : principal/adjoint seulement (`web/ctc_views.py:1350-1355`) ; FEC n'en a pas le droit, conformément à G13.
- Limite : indicateurs mémorisés insuffisants pour établir la validité actuelle d'un avis ; A13-01 n'est pas une usurpation du rôle FEC, mais un défaut de prérequis métier à la sortie.
- La présence de l'alias ST FEC sans poste ST v3 n'est pas automatiquement une erreur ni une permission manquante : articulation des référentiels À ARBITRER, sans inventer un mandat.
- Décision et transmission ne portent pas de garde explicite LEGACY dans ces vues. Compatibilité avec un dossier Phoenix et contrôles attendus de mandat/révision : NON TESTÉ, à confier au contrôle transversal.

## 8. Expérience utilisateur

La fonction serveur d'avis existe, mais la navigation étudiée ne fournit pas le moyen de la réaliser puis de la relire. Le risque opérationnel principal est une sortie autorisée à tort après un changement d'avis. Lisibilité responsive, accessibilité, performances et délivrance des notifications : NON TESTÉ par cet agent.

| Cas professionnel | Résultat et qualification |
|---|---|
| Normal : accepter une consultation attribuée en INDUSTRIAL | Première étape acceptée HTTP200 dans la sonde directeur ; workflow nominal complet et UI NON TESTÉ. |
| Dossier incomplet : examens non terminés | Transmission refusée si indicateur faux (CODE `web/ctc_views.py:1363-1364`) ; complétude documentaire réelle non relue ici. NON TESTÉ. |
| Opération interdite : un non-FEC décide, FEC transmet | Contrôles serveur explicites CODE ; refus NON TESTÉ par cet agent. |
| Erreur plausible : ancienne acceptation remplacée par un refus | Transmission incorrecte reproduite par directeur, TESTÉ A13-01. |
| Retour/correction : dossier renvoyé puis tentative de sortie | Sortie encore acceptée dans la sonde directeur, TESTÉ A13-03 ; reprise d'avis via interface NON TESTÉ. |

## 9. Recommandations sans modification

1. Faire dépendre la sortie de l'avis FEC actuel et de l'absence de renvoi ; définir le traitement et l'historisation des changements de décision, puis contre-tester A13-01/A13-03.
2. Raccorder une interface de décision et une relecture des avis déjà rendus, plutôt que restaurer sans analyse un ancien widget dormant.
3. Exiger la motivation attendue par G13 et rendre l'avis accessible à la coordination et aux destinataires autorisés avec sa version et sa date ; ne pas supposer qu'une notification ou un statut équivaut à la remise des conclusions.
4. Définir les réserves, la reprise après refus et les cas sans responsable ; les statuts et délégations supplémentaires doivent faire l'objet d'un arbitrage explicite.
5. Exploiter les champs industriels existants selon les besoins validés, puis tester droits/assignation/phase/gel, double décision, correction et transmission. Ne pas fusionner cet avis avec une décision d'adoption, d'homologation ou de publication.

## 10. Verdict individuel

**Partiellement fonctionnel.** Le socle de consultation, les contrôles de rôle/assignation/étape et l'enregistrement d'avis sont présents (CODE). La contre-vérification du directeur démontre une transmission incorrecte après refus FEC, et la navigation décisionnelle courante n'est pas raccordée dans les fichiers étudiés. Les autres réserves restent classées selon leur preuve ; aucun rendu navigateur, aucune délivrance externe et aucun parcours complet de norme n'ont été exécutés par cet agent.
