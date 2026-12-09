# POINTS À ARBITRER (décisions direction)

Ces points ne sont pas des bugs : ils relèvent d'un choix institutionnel ou produit. Aucune correction ne doit être appliquée avant décision.

| # | Sujet | Question | Constat | Preuve |
|---|---|---|---|---|
| A1 | Circuit cible | LEGACY, ST v3, ou coexistence ? | Deux circuits coexistent ; certaines vues v3 dépendent d'adhésions legacy désactivées | `ctc_views.py:132-138` ; `st_matrix.py` ; Transv. Parcours |
| A2 | Décision finale | Est-elle dans le périmètre legacy ? | 409 volontaire « circuit de commentaire du pôle 1 à raccorder » | `ctc_views.py:1576-1580` |
| A3 | Transmission Pilotage | Consolidation et validation finale obligatoires ? | Non vérifiées ; la voie de sortie contourne le jalon final | `ctc_views.py:1357-1370` |
| A4 | Arbitrage des retards | Quel acte ? relance, réallocation, décision motivée ? | Réservé au coordonnateur mais aucun endpoint | `delays_view.html:23` |
| A5 | Adjacent principal/adjoint | Co-décideurs égaux ou suppléants ? | Aucune distinction ; suppléance non modélisée | `st_matrix.py:72-93` |
| A6 | Approbation des demandes | Ouvre-t-elle un droit réel temporaire ou un simple avis ? | `permission_granted:False`, aucun effet | `ctc_views.py:1137-1145` |
| A7 | Étape 2 SIG | Maintenue ou abandonnée pour LEGACY ? | Étape affichée sans sortie ; aucun module | `governance/models.py:857-872` |
| A8 | SIG BEAU vs OVD | Distinction métier (couches/droits) ou organisationnelle ? | Droits identiques | `ctc_views.py:347,421-422` |
| A9 | Ciblage ACGT / SG-ITP | Qui décide l'examen ISO ? | Décision réservée ACGT, affectation au 1er ISO_EXPERT | `ctc_views.py:153-181,1251` |
| A10 | Toilettage légistique | `LegisticReview` remplacé par `STLegal*`, ou avis consultatif ? | Deux modèles ; v3 n'alimente pas la sortie CTC | `validation/models.py:17-42` ; `st_legal.py` |
| A11 | Rôle FEC en ST v3 | Créer un poste `liaison_fec` ou rester legacy ? | `it_btc`/FEC hors matrice | `st_matrix.py:34,40` |
| A12 | Poste chef logistique (7) | Capacités attendues ? | Aucune capacité calculée | `st_matrix.py:23` ; `ctc_views.py:91` |
| A13 | Chef Pôle 4 et admin système | Doit-il avoir `can_admin_system` sans portée d'audit `system` ? | Incohérence Phoenix/legacy | `st_matrix.py:90` ; `st_spaces.py:268-269` |
| A14 | Sous-rôles CTC réutilisés en ST v3 | Conserver ou découpler les identifiants ? | Contredit `REFERENTIEL_PHOENIX` | `st_matrix.py:20-35` ; `REFERENTIEL_PHOENIX.md:80,108` |
| A15 | Référentiel SC | Quel catalogue officiel ? 7 codes, libellés, `SC-ETR` ? | 3-4 listes divergentes ; `SC-ETR` fantôme | `st_ged.py:16` ; `catalogue.py` ; `phoenix_reference.json` |
| A16 | Environnement de production | `.env` vs `.env.production` ; SQLite ou PostgreSQL ? | Docker charge `.env` de dev ; sauvegarde PG non intégrée | `.env` ; `docker-compose.yml` ; `phoenix_backup.py:41-43` |
| A17 | Continuité de service | Cible RTO/RPO ; sauvegarde hors site/chiffrée ? | Aucune procédure ; sauvegarde locale non chiffrée | `phoenix_backup.py:40-86` |
| A18 | Pièces documentaires | Ajouter types REGISTRE_VOTE / PV_SC / ANNEXE / BORDEREAU ? | Aucun type dédié | `st_admin_models.py:33` |
| A19 | Confidentialité | Périmètre de lecture des réceptions/pièces et des `LegisticReview` | Lecture large pour plusieurs postes | `st_admin.py:23-33` ; `validation/views.py:65,129` |
| A20 | Pseudo-pôle `expertise` | Officiel ou provisoire ? | Absent de `POLES` et des 5 pôles Phoenix | `st_matrix.py:12-15,39` |
| A21 | Montants financiers de démonstration | À retirer ou à brancher sur le registre réel ? | Codés en dur, sans label | `financial_module.html:22-73` |
| A22 | Placeholder `Pôle 4` | Lot futur assumé ou hors périmètre ? | 5/5 entrées en « Module à venir » | `app.html:201-214` |
| A23 | Décider de la conformité institutionnelle | Les 19 sous-rôles CTC et 24 postes Phoenix doivent-ils rester hermétiques ? | Réutilisation d'identifiants et collisions | Transv. Conformité |
