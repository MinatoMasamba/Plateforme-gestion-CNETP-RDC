# Audit transversal D — Qualité technique

23 novembre 2026 · révision e610a29d · investigation indépendante `transverse_d`, consolidation sous contrôle du directeur. **CODE** : sources relues dans cette mission. **TESTÉ** : uniquement résultats exécutés et conservés par le directeur, explicitement attribués ci-dessous. Aucun test autonome, correction applicative, migration ni modification de donnée réelle par cet auditeur.

## 1. Périmètre et méthode

Frontières vues/services/modèles, cohérence des écritures, gardes d’accès et de phase, raccordement des composants, couverture et isolation des tests. Lecture des sources primaires et des logs de `06_PREUVES/RESULTATS_TESTS/`. Les rapports copiés de l’autre session ne constituent pas des preuves indépendantes de cette mission. Aucune mesure de charge, analyse exhaustive de complexité ou vérification de production.

La présence de plusieurs couches historiques n’est pas en elle-même une anomalie : LEGACY, ST v3 et Phoenix répondent à des contrats distincts. Le défaut commence lorsqu’une même opération peut produire des états incompatibles ou lorsqu’une voie contourne les règles exigées sur une autre.

## 2. Socle technique constaté

| Élément | Niveau et preuve | Appréciation limitée à la preuve |
|---|---|---|
| Services ST avec contrôle métier partagé | **CODE**, `apps/governance/st_operations.py:169-224` | Contrôle du pôle, de la révision, du type de registre, de la confirmation indépendante et du commentaire ; refus explicites. |
| Transactions et conflit optimiste GED | **CODE**, `st_ged.py:180-192,255-274` ; cas GED dans la suite du directeur | Verrou du dossier/version, comparaison de version de base, recontrôle de la dernière version et décision unique. Ce dispositif ne prouve pas la tenue à la charge SQLite. |
| Journal métier avec mandat | **CODE**, `st_operations.py:227-230` | `JournalMigration` reçoit l’acteur et le mandat. L’absence de certains scopes AuditLog ne signifie pas que toute la traçabilité ST est vide. |
| API spécialisée avec exceptions françaises | **CODE**, `api/v1/st_admin_views.py:33-41` | 400/409/404 encadrés pour les erreurs métier. Mais la classe de base ne fait que vérifier l’authentification : toute action supplémentaire doit appeler le contrôle métier. |
| Réglages de test neutralisant les services | **CODE**, `config/settings_test.py:15-53,71-75` | E-mail locmem, Celery eager, Channels/cache mémoire, fournisseurs externes désactivés. Le directeur a renforcé cette base par stockage/DB isolés et interdiction réseau ; ce renforcement ne doit pas être présumé dans n’importe quelle commande pytest. |

## 3. Défauts techniques consolidables

Les identifiants QT sont des repères transversaux, à dédupliquer avec les AC du rapport général.

| ID | Défaut, attendu et comportement observé | Preuve / reproduction | Gravité et confiance |
|---|---|---|---|
| QT-01 | Une introduction acceptée devrait initialiser les mêmes examens quelle que soit l’interface. `/reception/ validate_intake` le fait ; `/validation/ validate` appelle seulement la transition d’étape. | **CODE**, `web/ctc_views.py:1490-1491` contre `:1573-1574`. **TESTÉ directeur**, `sondes_audit.py::test_dashboard_intake_does_not_initialize_reviews` : entrée acceptée, MULTI_REVIEW et examens absents. Autre appel réel d’initialisation dans `api/v1/validation/views.py:329-330` : ne pas prétendre qu’il n’en existe qu’un. | **P1**, élevé ; défaut de contrat entre deux entrées, pas simple duplication. |
| QT-02 | La sortie CTC et le statut macro devraient être atomiques. `mark_signed_out` sauvegarde SIGNED_OUT avant la transition de la norme ; la vue ne porte pas de transaction englobante. | **CODE**, `models.py:894-903`, `ctc_views.py:1343-1370`. **TESTÉ directeur**, `sondes_complementaires.py::test_partial_transmission_persists_after_macro_failure` : erreur500, processus sorti, norme restée DRAFT. DRAFT est un état synthétique incohérent plausible ; production non vérifiée. | **P1**, élevé sur l’état partiel reproduit. |
| QT-03 | Un refus ou un renvoi doit invalider les prérequis d’envoi correspondants. La transmission lit des drapeaux mémorisés sans relire l’avis FEC ni `returned_to_sc_at`. | **CODE**, `ctc_views.py:1324-1329,1363-1370,1582-1589`. **TESTÉ directeur**, sondes FEC accepter→refuser→transmettre et renvoi→transmettre : sortie acceptée. | **P1**, élevé ; regrouper avec les anomalies métier de sortie. |
| QT-04 | Les mises à jour d’examen doivent respecter la phase et une politique de réexamen. La méthodologie vérifie rôle/assignation mais pas la phase, alors que la revue ISO/écologique/économique l’exige. Le flag `all_reviews_completed` ne retourne pas à faux. | **CODE**, `ctc_views.py:1193-1220` contre `:1274-1277` ; `models.py:874-892`. **TESTÉ directeur**, planificateur après INDUSTRIAL et scientifique après SIGNED_OUT : refus enregistré et drapeau conservé. | **P1**, élevé sur les sondes ; politique de retour métier à définir. |
| QT-05 | La validation légistique doit appliquer le même contrat de rôle, assignation, gel et étape que les autres décisions normatives. Le chemin `validate-ctc` utilise un flag global CTC et n’applique pas ces gardes. | **CODE**, `api/v1/validation/views.py:121-132,270-310`. **TESTÉ directeur**, IT non juriste valide, puis validation acceptée pendant gel/hors phase. La transaction interne existe (`:285`) ; elle ne compense pas les gardes absentes. | **P1**, élevé ; regrouper avec permissions, sans conclure que toutes les API sont ouvertes. |
| QT-06 | Une refonte de dashboard doit conserver les gestes métier nécessaires ou les remplacer explicitement. Les anciens widgets de décision et le hub de sortie ne sont pas inclus dans le shell actuel ; l’assignation donne un lecteur prioritaire. | **CODE**, recherches des noms `widget_traduction_iso`, `methodologie_chronogramme`, `matrice_impacts_eco_env`, `livre_cadrage_industriel`, `hub_routage_documentaire` dans les includes ; `ctc_views.py:618-638`, `assignations_view.html:81-85`. Absence de raccordement retrouvée, pas preuve VISIBLE par lecture. | **P1** potentiel sur capacité quotidienne ; confiance moyen sur impact global tant que les parcours navigateur n’ont pas éliminé les voies alternatives. |
| QT-07 | Les actions d’un ViewSet basé sur `IsAuthenticated` doivent appeler le contrôle de périmètre. `code_lookup` et `code_check` requêtent directement les codes/indexations. | **CODE**, `st_admin_views.py:33-34`, `st_ged_views.py:361-381`. **TESTÉ directeur**, `sondes_ged.py::test_code_lookup_non_st_account_reads_private_code` : lookup200 avec métadonnées à un non-ST alors que listeGED403. | **P1** pour cohérence d’accès aux métadonnées privées, élevé ; gravité finale à contextualiser par données déployées. |
| QT-08 | Les garanties de sauvegarde doivent survivre au mode d’exécution et couvrir les stockages utiles. Les vérifications utilisent `assert` et l’archive n’énumère que media/Phoenix. | **CODE**, `phoenix_backup.py:53-79`. Contrôles supprimables en Python optimisé ; stockages privés distincts étudiés par rapport18. Exécution `-O`, perte réelle et reprise complète **NON TESTÉ**. | **P2**, élevé sur code ; conséquences conditionnelles d’exploitation à dédupliquer avec rapport18. |

## 4. Résultats automatisés et interprétation des échecs

Résultats ci-dessous : campagnes conservées par le directeur au moment de cette revue ; la synthèse finale doit tenir compte de toute reprise ultérieure.

| Campagne | Résultat conservé | Ce qu’elle prouve / ne prouve pas |
|---|---|---|
| `suite_ciblee.log` et XML | 139 réussites, 1 échec sur140 | Nombreux contrats ST/réception/GED/permissions exercés. Aucun certificat de parcours complet ni de production. |
| `suite_transversale.log` et XML | 55 réussites, 3 échecs, 1 désélection | Les trois échecs ci-dessous ne doivent pas devenir trois anomalies applicatives sans corriger d’abord le harnais. |
| `contre_verifications.log` | 10 sondes réussies | Assertions du comportement observé, y compris anomalies ; « passé » ne signifie pas « conforme ». |
| `contre_verifications_complement.log` | 5 sondes réussies | Confirme gardes/états incohérents sur données fictives. |
| `contre_verifications_ged.log` | 2 sondes réussies | Métadonnées de code et faux doublons entre versions, pas recette de toute la GED. |

### Échec PV : un écart réel entre contrat de test et périmètre courant

Le test `tests/test_post6_administration.py:148-152` attend400 pour un coordonnateur ST01 non participant. `ReunionViewSet.get_queryset` applique d’abord la portée participant/organisateur/secrétaire aux comptes sans flag global (`api/v1/meetings/views.py:64-75`), puis intersecte le périmètre de mandat (`:76-85`). `MeetingScopedRecords` réutilise cette sélection (`:774-778`) avant `sign.get_object()` (`:832`), donc le PV est introuvable et produit404 avant le refus métier400. **TESTÉ directeur** : ce404 ; **CODE** : explication de l’intersection. **À ARBITRER** : accès attendu d’un coordonnateur confirmé à un PV CTC hors participation. Aucun octroi global de flag ni contournement n’est recommandé pour « faire passer » le test. Aucune signature interdite n’a été démontrée.

### Trois échecs de harnais à exclure des défauts de production démontrés

1. `test_report_templates_versions_and_exports` attend le modèle système `activity`, créé par `RunPython` dans `apps/governance/migrations/0038_st_report_templates.py:4-17`. La campagne `--nomigrations` ne rejoue pas ce peuplement. L’échec ne prouve donc pas la disparition d’un modèle dans l’installation migrée.
2. Les deux tests du communiqué officiel cherchent le manifeste sous `settings.BASE_DIR / communiquer` (`apps/messaging/official_dispatch.py:19-25`). Le BASE_DIR isolé de la campagne ne contient pas ces ressources. Le `FileNotFoundError` établit un prérequis manquant du harnais ; il ne démontre ni défaut du manifeste original ni envoi réel. Une reprise doit apporter des ressources de test adaptées sans réactiver de destinataires ou services réels.

Ne pas utiliser ces trois erreurs pour gonfler le nombre d’anomalies. Les premières tentatives de tests interrompues ne sont pas des suites réussies. Les avertissements ReportLab de dépréciation ne prouvent pas un échec d’export.

## 5. Dette de maintenance et limites techniques

- **CODE** : les règles d’une même transition sont réparties entre vues web, API et méthodes de modèle. L’extraction d’un service unique pour introduction/sortie serait justifiée par QT-01 à05, pas par la seule taille de `ctc_views.py`.
- **CODE** : le socle services ST offre déjà transactions, révisions et journal explicite. Réutiliser ces motifs est plus sûr que créer de nouveaux régimes de droits implicites.
- **NON TESTÉ** : concurrence des doubles transmissions, garanties sous charge, contention SQLite WAL/IMMEDIATE, comportement PostgreSQL, latence des exports, consommation mémoire de gros fichiers, panne de broker et résilience asynchrone. Une lecture `select_for_update` n’est pas une preuve de verrouillage effectif identique sur SQLite et PostgreSQL.
- **NON TESTÉ** : parité Flutter/Web, couverture de toutes les routes, restauration applicative complète et chaîne de déploiement réelle. Aucun accès réseau ou service externe du poste réel ne découle des tests isolés.
- **CODE** : des types de pièces et champs existent sans interface ; leur présence ne prouve ni disponibilité métier ni bug. Examiner séparément une fonction non livrée et une transition incorrecte d’une fonction existante.

## 6. Recommandations et verdict

Priorité : fixer les contrats des transitions et autorisations sensibles, puis unifier leur application serveur ; ajouter des tests de conformité qui échouent face aux anomalies reproduites ; raccorder et recetter les gestes UI après stabilisation du contrat. Une sonde qui réussit parce qu’une anomalie existe ne doit pas devenir un test de non-régression exigeant cette anomalie.

Pour le harnais : séparer schéma sans migrations, données de référence nécessaires et ressources immuables de test ; neutraliser e-mail/réseau et stockages avant tout essai ; consigner les échecs d’environnement distinctement. Conserver le refusPV jusqu’à arbitrage du périmètre.

**Verdict : Partiellement fonctionnel.** Le projet comporte un socle ST testé et des protections réelles, mais plusieurs voies actives produisent des états contradictoires ou appliquent des gardes inégales. Les défauts critiques de cohérence étudiés sont reproductibles sur données fictives ; les performances, la concurrence, le déploiement et la reprise réelle restent **NON TESTÉ**. Aucune conclusion de disponibilité totale n’est soutenable sur cette couverture.
