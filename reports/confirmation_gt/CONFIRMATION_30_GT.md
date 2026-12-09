# Confirmation des 30 GT documentés

> Historique : cette opération précède la nouvelle instruction de retirer tout statut des GT. Le champ a depuis été supprimé par la migration 0044 ; les traces de confirmation restent consultables. Voir [l’état actuel](../gt_sans_statut/RAPPORT.md).

Instruction utilisateur : « Les 30 GT documentés ».

Vérification UTC : 2026-10-31T23:11:13.088142+00:00

## Résultat

- 30 GT existants : `PROPOSED` → `VALIDATED` dans `db.sqlite3`.
- 5 GT du tome 4 conservés au statut `PROPOSED`.
- Intitulés, missions, codes, sous-commissions et références sources conservés.
- Un événement `JournalMigration` et un événement `AuditLog` créés par GT, dans la même transaction que la confirmation.
- Exécution technique sur instruction utilisateur ; aucune validation attribuée à Pius NGOIE ONOMBA ni au mandat du poste 6.
- Aucun mandat, droit, compte ou rattachement d’expert créé ou modifié. Aucune norme validée.
- Sauvegarde SQLite cohérente créée avant l’opération ; fichier local exclu de Git.

## Périmètre confirmé

| Code | Groupe de travail | Trace de migration | Audit |
|---|---|---:|---:|
| SC-SOCLE-GT1 | Terminologie, symboles et métrologie normative | 62 | 49 |
| SC-SOCLE-GT2 | Caractérisation physique et mécanique des matériaux | 63 | 50 |
| SC-SOCLE-GT3 | Liants hydrauliques, bétons et produits manufacturés | 64 | 51 |
| SC-SOCLE-GT4 | Évaluation de la conformité et assurance qualité des laboratoires | 65 | 52 |
| SC-SOCLE-GT5 | Valorisation des matériaux locaux et éco-matériaux | 66 | 53 |
| SC-IT-GT1 | Routes, Conception géométrique & dimensionnement | 67 | 54 |
| SC-IT-GT2 | Ponts et ouvrages d'art | 68 | 55 |
| SC-IT-GT3 | Infrastructures ferroviaires | 69 | 56 |
| SC-IT-GT4 | Infrastructures aéroportuaires | 70 | 57 |
| SC-IT-GT5 | Infrastructures portuaires et fluviales | 71 | 58 |
| SC-GF-GT1 | Reconnaissance des sols et investigations in situ | 72 | 59 |
| SC-GF-GT2 | Mécanique des roches et risques naturels | 73 | 60 |
| SC-GF-GT3 | Fondations superficielles et profondes | 74 | 61 |
| SC-GF-GT4 | Ouvrages de soutènement et amélioration des sols | 75 | 62 |
| SC-GF-GT5 | Auscultation, diagnostic et pathologie géotechnique | 76 | 63 |
| SC-OH-GT1 | Hydrologie et modélisation des bassins versants | 77 | 64 |
| SC-OH-GT2 | Barrages, digues et réservoirs | 78 | 65 |
| SC-OH-GT3 | Drainage et assainissement routier/urbain | 79 | 66 |
| SC-OH-GT4 | Aménagements hydro-agricoles et irrigation | 80 | 67 |
| SC-OH-GT5 | Adduction d'eau potable et ouvrages de captage | 81 | 68 |
| SC-ENV-GT1 | Évaluations environnementales et sociales (EES) | 82 | 69 |
| SC-ENV-GT2 | Gestion et valorisation des déchets de construction | 83 | 70 |
| SC-ENV-GT3 | Hygiène, santé et sécurité au travail (SST) | 84 | 71 |
| SC-ENV-GT4 | Protection des ressources en eau et prévention des pollutions | 85 | 72 |
| SC-ENV-GT5 | Résilience climatique et développement durable | 86 | 73 |
| SC-BAT-GT1 | Conception architecturale et structurelle | 87 | 74 |
| SC-BAT-GT2 | Sécurité incendie et accessibilité | 88 | 75 |
| SC-BAT-GT3 | Efficacité énergétique, thermique et acoustique | 89 | 76 |
| SC-BAT-GT4 | Urbanisme et aménagement urbain | 90 | 77 |
| SC-BAT-GT5 | Transition numérique et BIM (Building Information Modeling) | 91 | 78 |

## Tome 4 conservé en proposition

Le référentiel utilise encore le code historique `SC-VRD` pour ces cinq groupes. La matrice v3 retient SC-ETR et laisse la définition de ses groupes à la sous-commission une fois constituée. Cette confirmation ne renomme pas ces entrées et ne les rend pas officielles.

| Code conservé | Statut |
|---|---|
| SC-VRD-GT1 | PROPOSED |
| SC-VRD-GT2 | PROPOSED |
| SC-VRD-GT3 | PROPOSED |
| SC-VRD-GT4 | PROPOSED |
| SC-VRD-GT5 | PROPOSED |

## Conséquence pour le poste 6

Les 30 groupes satisfont désormais la condition de statut du référentiel utilisée par la réception administrative. Les autres contrôles restent appliqués : expéditeur mandaté dans la SC, vote strictement supérieur à 75 %, pièces obligatoires, date cohérente et contrôle administratif. Confirmer un GT n’enregistre aucune réception et ne valide aucune norme.

Preuves détaillées : `confirmation_30_gt.json`, `verification_interface.json`, captures `gt_confirmes_desktop.png` et `gt_confirmes_mobile.png`.

## Vérification de l’interface réelle

PASS sur `http://127.0.0.1:8001/ctc/` : l’API du catalogue renvoie 30 groupes `VALIDATED` et cinq `PROPOSED`. Le formulaire du poste 6 charge les cinq groupes confirmés de SC-IT et permet leur sélection sur ordinateur et téléphone. Captures visualisées, aucun débordement mobile ni erreur JavaScript relevé. Aucune réception n’a été créée pour ce contrôle.
