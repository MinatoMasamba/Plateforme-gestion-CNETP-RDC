# Audit initial du reporting spécialisé des 24 postes

Examen du dépôt et de la base SQLite locale `/home/minato/project/db.sqlite3` le 14 décembre 2026. Les chiffres ci-dessous décrivent cette instance locale. Le référentiel proposé par l’utilisateur concerne 24 postes Phoenix, quatre postes centraux et cinq pôles de quatre postes. La sélection ST actuellement active dans la plateforme désigne une autre matrice de 19 postes.

## Inventaire vérifié

| Élément | État local |
| --- | --- |
| `STReportTemplate` | 68 modèles, dont les 49 codes du référentiel R-C/R-D/R-T/R-L/R-E/R-S/R-X, F, C et ITP |
| `STReport` | 0 rapport |
| `reporting.Report` | 0 rapport |
| `ReportTypePermission` | 0 autorisation par modèle |
| `ReportEvidence`, `ReportEvent`, `FinancialLine` | 0 enregistrement dans chaque table |
| Catalogue du module `reporting` | 37 types N, M, F, C, ITP, P et S, indépendants des codes R-C à R-X |
| Version Phoenix à 24 postes ST | `phoenix-2026-10`, statut `PROPOSED` |
| Version ST sélectionnée pour l’interface CTC | `st-matrice-v3-2026-10-31`, statut `SUSPENDED`, accès ST activé par politique locale |
| Mandats actifs sur les 19 postes ST v3 | 4, dont deux de démonstration, un compte de recette et un essai local du poste 8 |
| Habilitations `HabilitationAction` actives sur ST v3 | 0 |

Les 19 modèles supplémentaires aux 49 codes du référentiel comprennent dix sources importées et neuf modèles de présentation. Le total courant de 68 ne justifie pas de créer 68 nouveaux rapports métier.

## Deux circuits présents

`apps/governance/st_report_models.py`, `st_reports.py` et `/api/v1/st/reports/` gèrent les rapports de travail ST. Ils conservent les versions et relient une rédaction à un mandat. Le chef de pôle peut actuellement modifier un rapport du même pôle par `save_report`, et le coordonnateur peut lire tous les rapports via `visible_reports`. Ce circuit ne porte ni visa hiérarchique complet ni consolidation structurée.

`apps/reporting/` fournit les brouillons, événements, pièces privées, lignes financières, contrôle, approbation et exports. Il exige une version d’organisation `ACTIVE`, un mandat actif, une habilitation explicite et une permission par type. L’accès à `/ctc/rapports/` redirige vers les rapports de travail ST quand aucune version d’organisation n’est en vigueur. Le modèle `Report` ne relie pas encore un rapport de pôle à ses rapports individuels ni une synthèse générale à ses cinq sources.

Le catalogue `apps/reporting/catalog.py` et les 49 modèles `STReportTemplate` ne partagent pas les mêmes codes ni les mêmes rubriques. L’écran de création institutionnel ne peut donc pas proposer directement R-D03 ou R-S03 à partir des modèles ST existants.

## Écarts à résoudre avant activation

1. **Référentiel applicable.** Les 24 postes Phoenix proposés et les 19 postes ST v3 actuellement sélectionnés diffèrent. Les codes ST-AD, ST-APP, ST-COORD, ST-CSC, ST-LC et ST-RE existent dans une version Phoenix `PROPOSED`. Plusieurs titres de postes y sont vides. La correspondance entre une fonction de la proposition, un poste et un compte reste à approuver.
2. **Mandats et droits.** Aucune permission `ReportTypePermission` ni habilitation active ST v3 ne permet de produire le rapport institutionnel dans la base locale. La règle de droit doit être liée au poste effectivement mandaté, à la période et au type de rapport.
3. **Édition des constats.** Le service ST permet au chef de pôle de réviser le rapport de son collaborateur. Le circuit demandé exige des constats individuels immuables après soumission, un renvoi motivé et une synthèse de pôle distincte.
4. **Sources suggérées.** `apps/reporting/services.py::source_suggestions` interroge parfois toutes les normes ou tous les profils experts pour les types collectifs. Les requêtes doivent passer par un périmètre vérifié côté serveur avant toute proposition de chiffres ou détail.
5. **Consolidation.** Aucun lien de filiation, indicateur défini une seule fois, règle de dédoublonnage ni instantané de consolidation par niveau n’a été identifié. Les totaux de réunions, versions et présences doivent être recomptés par identifiant stable.
6. **Preuves et indisponibilité.** Le module institutionnel exige une référence par rubrique et une preuve avant soumission. Il faut distinguer dans chaque rubrique « zéro vérifié », « non renseigné » et « non vérifiable », avec date d’extraction et définition du calcul.

## Matrice à faire approuver avant le raccordement

| Niveau | Postes ou habilitation | Modèles préparés | Destination |
| --- | --- | --- | --- |
| Coordination | ST-COORD-01 à 04 | R-C01 à R-C06 | Synthèse ST et transmission autorisée |
| Analyse documentaire | ST-AD-01 à 04 | R-D01 à R-D04 | Rapport documentaire du pôle |
| Appui et formation | ST-APP-01 à 04 | R-T01 à R-T04 | Rapport de service et formation |
| Logistique et communication | ST-LC-01 à 04 | R-L01 à R-L04 | Rapport de soutien opérationnel |
| Relations extérieures | ST-RE-01 à 04 | R-E01 à R-E04 | Rapport des consultations et partenariats |
| Coordination SC | ST-CSC-01 à 04 | R-S01 à R-S04 | Rapport SC, GT et production normative |
| Examens spécialisés | Habilitation métier confirmée | R-X01 à R-X10 | Annexe au rapport du pôle compétent |

Cette matrice décrit une correspondance de **codes de modèles**. Elle ne constitue aucune nomination ni octroi de droits. Le sens précis d’ARM, le circuit de visa, les destinataires et les sources financières restent à confirmer.

## Découpage d’implémentation proposé

1. Choisir la version d’organisation applicable et valider la table poste → compte → mandat → rapport. Inventorier les 49 modèles rubrique par rubrique, en conservant leurs codes historiques.
2. Établir `reporting.Report` comme document institutionnel et garder `STReport` pour les brouillons et rapports historiques. Raccorder les modèles ST autorisés par une correspondance explicite, sans réécrire les anciens rapports.
3. Ajouter une provenance structurée par indicateur, un instantané daté, des liens de filiation entre rapports et des transitions qui conservent les versions individuelles.
4. Déployer d’abord R-D et R-S avec des sources filtrées, un contrôle de pôle et une consolidation vérifiable. Étendre ensuite les autres familles, les rapports spécialisés et les synthèses COPIL/Cabinet.

Aucune migration, nomination, activation de droit ou donnée métier n’a été modifiée pendant cet audit.
