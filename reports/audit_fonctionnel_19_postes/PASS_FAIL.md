# Recette fonctionnelle — PASS / FAIL

Date : 31 octobre 2026. Preuves sur copie isolée ; aucune nomination réelle ni diffusion extérieure.

**Verdict : FAIL pour la capacité globale des 19 titulaires à accomplir leurs missions de bout en bout.**

Les statuts ci-dessous suivent les dix critères de la demande. Les 83 tests ciblés réussis sont une preuve technique, pas 83 parcours utilisateurs complets.

| Parcours | Statut | Obstacle déterminant |
|---|---|---|
| A — norme complète | PARTIEL | Pilotage des examens et commentaire P1 absents ; validation finale refusée plutôt que contournable |
| B — renvoi/reprise | FAIL | Reprise explicite et notification SC non raccordées à la décision |
| C — retard vote/rapport | FAIL | Calcul depuis réception ; module de relance absent |
| D — réunion/PV/présences | PARTIEL | Backend existant ; chaîne complète dans l’interface ST non démontrée |
| E — rapport institutionnel | PARTIEL | Saisie et PDF vérifiés pour les 19 ; agrégation/validation/destinataires officiels non raccordés |
| F — changement SC | PARTIEL | Circuit bureau SC/DNR/confirmation non exécuté de bout en bout |
| Jetons officiels | BLOQUÉ PAR DÉCISION MÉTIER | Règle de calcul officielle non fournie |

## Corrections effectuées

- Consolidation refusée avant fin des examens et hors étape d’examen.
- Validation finale refusée sans rapport SC, entrée, examens et consolidation ; prérequis de commentaire P1 explicitement manquant.
- Dossiers Phoenix refusés dans les actions historiques consolidation/validation.
- Décision déjà prononcée : conflit HTTP 409 ; reprise explicite requise. Test concurrent PostgreSQL restant.
- Demandes opérationnelles : commentaire obligatoire, verrou transactionnel et événement d’audit ; aucun droit technique créé par cette approbation.
- Interface : distinguer validation d’entrée et décision finale indisponible.

## Preuves et portée

- `preuves/resultats.json` : réponses HTTP, objets DB, événements et couverture navigateur.
- `preuves/pytest_final.log` : 83 tests réussis, avertissements de dépendances uniquement.
- `preuves/rapport_poste_1.pdf` à `rapport_poste_19.pdf` : exports de rapports manuels synthétiques, sans valeur officielle.
- `scripts/audit_ctc_functional.py` : copie SQLite isolée, créations par API/DB, captures et saisie PTN depuis le navigateur.
- `MATRICE_BESOINS_FONCTIONNALITES.md` : diagnostic par responsabilité, écran, source, donnée et statut.

Aucune réception SMTP/FCM réelle n’a été testée. Les notifications désactivées pour la recette ne constituent pas une preuve de livraison à un destinataire. Aucun vote GT réel n’a été exécuté : le dossier injecté est une donnée synthétique pour tester les étapes ST.

## Ordre nécessaire avant la formation

1. Affectation des experts mobilisés et rédaction des avis ; aucune nomination automatique par ancien rôle.
2. Consolidation structurée, commentaire chef P1, décision historisée et notification aux SC, reprise/version après renvoi.
3. Dépôt GED contrôlé et paramètres PTN structurés ; confirmation et versions.
4. Plan/livrables/retards depuis vote ; relances et états poste 9 → chef 8.
5. Chaîne réunions/participants/PV/présences ; états financiers avec justificatifs.
6. Comptes avec double contrôle, sauvegarde/restauration isolée, incidents, formation, communication et usagers.
7. Relancer A à F avec pièces, destinataires, tableaux de bord et audit ; contrôle de concurrence PostgreSQL.

Couverture navigateur enregistrée : 38/38 parcours. Tout parcours manquant reste non vérifié.

## Résultats complémentaires et corrections après visualisation

- Demande poste 6 : sans commentaire HTTP 400 ; avec commentaire HTTP 200 ; état APPROVED en base ; une notification interne ; une trace AuditLog ; permissions directes inchangées. Preuve : `actions_complementaires.json`.
- Comptabilité : dépense USD 125,50 préparée par le poste 15 et confirmée séparément par chacun des postes 13 et 14, avec STConfirmation en base. Ces essais ne prouvent pas les états mensuels et justificatifs.
- Logistique : refus HTTP 403 initial du poste 7 identifié et corrigé ; création réservée à ce poste pour ST/CTM/WG, sans droit de création Pilotage. Test ciblé : `pytest_logistique.log`, 1 réussi. Régression réunions/isolation : `pytest_corrections.log`, 25 réussis.
- PTN : la première saisie navigateur produisait HTTP 201 en base puis une erreur «response.json is not a function». Les nouveaux composants attendaient Response alors que apiFetch retournait du JSON. Correction : ctcFetchResponse pour PTN, réunions, consolidation et décision ; contrat historique apiFetch conservé. Ne pas interpréter le HTTP 201 initial comme un succès utilisateur.
- Poste 6 : accès direct ajouté vers les dossiers, demandes et réunions ; clic réception → dossiers vérifié en PC et mobile dans `reception_recapture.log`.
- Bouton réunion renommé «Créer la réunion» : une création ne constitue pas à elle seule la preuve de convocations reçues.

Les captures des opérations corrigées sont complétées après retour de navigation et apparition de la ligne créée ; les premières captures prises pendant le rechargement ne sont pas retenues comme résultat validé.

### Revisualisation finale des corrections

`preuves/operations_recapture_finale.log` confirme les quatre saisies depuis les formulaires : réunion poste 7 et PTN poste 12, en PC et mobile, HTTP 201 puis ligne créée retrouvée dans la vue après rechargement, sans erreur JSON. `preuves/ptn_correction_db.json` confirme les révisions PTN persistées. La capture mobile montre le formulaire remis à zéro et les champs agrandis ; la liste est plus bas dans la page. Cela valide ces sous-opérations, pas les convocations reçues ni le cycle complet d’un PTN.

Les champs de saisie et boutons des formulaires ont reçu une hauteur minimale de 42 px ; les zones de texte restent extensibles. La couverture initiale compte 38 parcours et 19 postes, sans erreur JavaScript enregistrée ; l’erreur PTN initiale était capturée par le formulaire, donc absente du journal pageerror.

## Corrections du 1er novembre 2026

- Postes 13 et 14 : module « Avis juridiques » livré en remplacement de l’écran d’attente. Demandes, avis motivés, double contrôle indépendant (l’auteur ne confirme pas son avis), versement au dossier, clôture, pièces privées et journal `ctc_legal`. `tests/test_st_legal.py` → 5 réussis ; recette desktop/tablette/mobile sans débordement ni erreur JavaScript ; téléchargements HTTP 200. Rapport : `reports/poste13_legal/RECETTE_POSTE13_LEGAL.md`.
- Poste 11 : « Répartition par tome » groupait par sous-commission et affichait `SC-IT` trois fois. Correction dans `apps/governance/st_ged.py` (regroupement par tome, clé `tome`), `api/v1/st_ged_views.py` et `templates/static/js/ged-workspace.js`. Test ajouté ; `tests/test_st_ged.py` → 11 réussis ; recette navigateur desktop/tablet/mobile de nouveau PASS. Rapport : `reports/poste11_ged/RECETTE_POSTE11.md`.
- Barre supérieure : à 1440 px, le titre et les liens rapides passaient sur deux lignes, et le libellé de pôle de la barre latérale était tronqué. Titre sur une ligne, profil tronqué proprement, liens rapides en icônes sous 1536 px, libellé latéral sur deux lignes. Contrôle 1600/1440/1280/1024/768/390 px : aucun débordement, aucune erreur JavaScript (`reports/poste13_topbar/layout.json`). Captures corrigées : `captures/13/espace_p3_desktop_corrige.png`, `captures/13/espace_p3_mobile_corrige.png`.
- Ces corrections ne changent pas le verdict global : les parcours A à F et les jetons restent aux statuts ci-dessus.

## Mise à jour du 1er novembre 2026 — GED du poste 11

Le diagnostic ci-dessus correspond à l’audit initial et n’est pas une photographie automatiquement actualisée de tous les modules. Le lot GED a depuis ajouté le dépôt privé contrôlé, l’indexation sur rapport réel, les codes autorisés par le chef, les versions, la comparaison, la restauration, les anomalies et leur résolution. Les anciens constats d’absence de ces fonctions pour le poste 11 sont remplacés par cette nouvelle recette ciblée.

Le parcours réception → rapport réel → autorisation du code → indexation du poste 11 → confirmation documentaire du poste 10 → validation d’entrée par la coordination a été exécuté sur copie isolée. La norme reste à RECEPTION après l’indexation ; seule la coordination la fait passer à l’étape suivante. Aucun PASS global des 19 missions n’est déduit de ce résultat.

Références actuelles : [recette du poste 11](../poste11_ged/RECETTE_POSTE11.md), [design system](../poste11_ged/DESIGN_SYSTEM.md), [contrôle visuel des 19 postes](../poste11_ged/RAPPORT_UI_19_POSTES.md), [limites et fonctions non opérationnelles](../poste11_ged/FONCTIONNALITES_NON_OPERATIONNELLES.md).

## Mise à jour du 1er novembre 2026 — registre de réception du poste 6

L’écran « Réception norme » reprend le template « Registre & circuit des normes (7 Tomes) » : barre des 7 étapes avec « Réception ST » seule active, filtres recherche / tome / statut, tableau Code & Tome, Intitulé, Groupe, Version, Étape, Documents & avis et Actions. Le tome est dérivé de la sous-commission réellement enregistrée dans la réception ; sans réception, il reste explicitement « Tome à confirmer ».

Le menu ST-V3-06 est aligné sur `prompt` : Réception norme, Mes travaux, Demande et traitement, Circuit des normes, Rapport, puis Réunions et Organisation du ST. La navigation entre ces entrées est vérifiée sur desktop.

La réception reste contrôlée : « Préparer la réception » ouvre le formulaire avec vote et justificatifs, « Voir » ouvre le dossier. Aucun raccourci ne permet d’enregistrer une réception sans les contrôles du poste 6. Recette : `reports/reception_template/RECETTE_RECEPTION_TEMPLATE.md` ; `pytest` ciblé 22 + 10 réussis ; desktop/tablette/mobile sans débordement ni erreur JavaScript.

Ce lot ne change pas le verdict global : les parcours A à F et les jetons restent aux statuts ci-dessus.
