# Poste 11 — GED et indexation documentaire

## Résultat livré

Le compte **superuser / sourceacademique@gmail.com** a été affecté au poste **ST-V3-11**, gestionnaire GED du pôle 2. Son ancien mandat ST-V3-06 a été terminé et conservé ; l’identité du compte, ses attributs d’administration et les titulaires nominaux de la matrice ne sont pas remplacés. L’attribution et sa justification sont enregistrées dans `attribution.json` et le journal de gouvernance. Aucun courriel externe de nomination n’a été transmis : l’exécution utilise le backend de messagerie local de test.

Un espace documentaire spécialisé remplace le tableau de bord générique du poste 11 : file centrale, fiche d’indexation, documents, codification, versions, anomalies et activité. Le chef du pôle 2 accède au même composant avec le périmètre du pôle et ses actions de confirmation et d’autorisation des codes. Le poste 11 consulte ses indexations et la file commune des dossiers reçus restant à traiter.

Les opérations créant des dossiers, pièces et codes de recette ont été réalisées **exclusivement sur une copie isolée de la base**. Les captures du serveur local réel sont conservées séparément dans `serveur_reel/` et montrent les données réelles, sans injection des exemples de la maquette.

## Données réelles et préconditions

Lors du contrôle du compte réel, aucun dossier réceptionné admissible ne figure dans sa file : les quatre indicateurs valent zéro. Le processus historique présent n’a pas de réception enregistrée ni de rapport de SC attaché. Le passage du compte au poste 11 ne fait pas avancer artificiellement ce dossier.

Pour indexer un dossier réel, le poste 6 doit avoir enregistré sa réception et attaché le rapport de revue ; le chef du pôle 2 doit avoir autorisé un code pour cette norme et cette SC. La seule date ou référence textuelle d’un rapport ne suffit pas. Aucune nomenclature de formatage des codes n’a été inventée.

## Parcours métier effectivement exercé

1. **Poste 6** : réception et pièces justificatives enregistrées ; rapport de revue rattaché à une réception réelle dans le jeu isolé.
2. **Poste 10** : code autorisé depuis son formulaire, avec norme, SC et référence d’autorisation.
3. **Poste 11** : sélection du dossier et du code, dépôt d’un document privé, lecture du rapport et attestation de lisibilité, observation, confirmation d’indexation.
4. **Django** : vérification du contenu PDF/PNG/JPG, taille maximale de 10 Mio, empreintes, origine SC/GT, code autorisé, absence d’anomalie ouverte et révision courante ; création d’une version et d’une entrée GED immuable.
5. **Poste 10** : notification interne, contrôle de la version courante, confirmation ou retour motivé.
6. **Coordination** : validation d’entrée distincte, accessible après confirmation documentaire. Le poste 11 ne dispose pas de cette décision.

L’indexation ne modifie pas le statut officiel de la norme et laisse le processus à l’étape **RECEPTION**. Dans le scénario testé, seule l’action ultérieure de la coordination le fait passer à **MULTI_REVIEW**.

## Résultats de recette

| Scénario | Résultat | Vérification |
|---|---|---|
| Indexation avec réception, rapport réel, code autorisé et fichier | PASS sur le périmètre testé | POST 201 en desktop 1440×1000, tablette 820×1180 et mobile 390×844 ; données ORM, audit et notification vérifiés |
| Rapport seulement déclaré par date/référence | PASS du refus | Indexation impossible sans pièce réelle |
| Fichier illisible, faux format ou supérieur à 10 Mio | PASS du refus | Contrôle serveur, aucune entrée GED créée |
| Images PNG/JPG réelles | PASS côté backend | Fichiers acceptés et conservés ; aucun texte OCR inventé |
| Intégrité du rapport altérée | PASS du refus | Empreinte SHA256 contrôlée à nouveau |
| Checkbox de vérification contournée | PASS du refus | Contrôle indépendant côté serveur |
| Code libre ou autorisation par le poste 11 | PASS du refus | Catalogue lié à la norme/SC ; autorisation réservée au poste 10 |
| Dépôt suivi d’un clic rapide | PASS après correction | Confirmation bloquée durant le dépôt et l’actualisation ; vérification réinitialisée lorsqu’une nouvelle source est sélectionnée |
| Révision obsolète / deux confirmations d’indexation sur la même base | PASS du refus | Conflit 409 ; une seule version créée |
| Nouvelle version documentaire | PASS | Versions 1 et 2 conservées, sources et empreintes distinctes |
| Comparaison | PASS | Différence de fichier et de texte PDF constatée dans le navigateur |
| Restauration | PASS | Création de v3, lien vers v1, aucune ancienne version ni pièce effacée |
| Anomalie et résolution | PASS | Blocage puis reprise ; motif initial et résolution conservés ; réception intacte |
| Retour du chef pour correction | PASS côté backend | Décision conservée, nouvelle préparation possible, seule la version courante alimente les contrôles à effectuer |
| Confirmation documentaire par le poste 10 | PASS | POST 201 ; aucune validation d’entrée automatique |
| Validation d’entrée par le poste 11 | PASS du refus | Réservée à la coordination, y compris avec le compte superuser affecté au poste 11 |
| Version normative ajoutée hors GED après confirmation | PASS du refus d’entrée | Nouvelle indexation nécessaire avant la décision d’entrée |
| Accès d’un autre poste / fichiers hors périmètre personnel | PASS du refus | 403/404 ; fichiers nouveaux servis par une route privée |
| Statistiques et compteurs | PASS sur les cas testés | Indexations hebdomadaires, dossiers distincts par tome, délais sur dates disponibles ; versions antérieures non comptées comme confirmations courantes |
| Rendu des 19 postes | CONTRÔLE VISUEL UNIQUEMENT | 57 captures et refus de navigation ; aucun PASS métier global déduit |

## Tests et preuves

- **80 tests ciblés réussis**, un avertissement de dépendance ReportLab : `tests_final.log`.
- Contrôle supplémentaire de routage et de conflit : **1 test relancé et réussi**, non ajouté comme cas unique aux 80 précédents ; `routage_final.log`.
- Django check : aucun problème ; `django-check.log`.
- Ruff sur les modules concernés : aucune erreur ; `ruff.log`.
- Syntaxe JavaScript : `node --check` réussi.
- Migration additive `governance.0045_st_ged` appliquée ; aucune migration manquante au contrôle (`migrate.log`, `migrations-check.log`).
- Parcours navigateur : `recette/parcours.json`, `navigateur.log`, `scripts/check_post11_ged.py`.
- Compte réel et données présentes : `serveur_reel/verification.json` ; aucune donnée métier créée par ce contrôle.
- Rendu et navigation des 19 postes : `19_postes/synthese.json`, `19_postes/resultats.json`, captures et planches.

## Avant / après

Avant : captures historiques du même poste, conservées dans `../recette_prompt/final2/ST-V3-11/indexation_pc.png`, `indexation_mobile.png`, `ged_pc.png` et `ged_mobile.png`. Elles illustrent l’état antérieur du poste ; leurs données ne sont pas une photographie actuelle de la base.

Après, jeu isolé : `recette/tableau_bord_*.png`, `fiche_indexation_*.png`, `indexation_enregistree_*.png`, `bibliotheque_*.png`, `activite_graphiques_*.png`, `comparaison_versions_desktop.png`, `anomalie_desktop.png`, `autorisation_codes_chef_p2.png`, `confirmation_chef_p2.png` et `menu_mobile.png`.

Après, compte réel : `serveur_reel/tableau_bord_*.png`, `indexation_*.png` et `menu_mobile.png`.

## Sources de l’implémentation

- Modèles additifs : `apps/governance/st_ged_models.py`, `apps/governance/migrations/0045_st_ged.py`.
- Services et contrôles : `apps/governance/st_ged.py`, `apps/governance/st_files.py`.
- Contrat API : `api/v1/st_ged_views.py`, routes `/api/v1/st/ged/`.
- Composant réutilisable : `templates/ctc/app/components/ged_workspace.html`.
- Styles et interactions : `templates/static/css/ged-workspace.css`, `templates/static/js/ged-workspace.js`.
- Parcours de régression : `tests/test_st_ged.py` et suites ST/CTC existantes.

Les limites, décisions encore nécessaires et fonctions non recettées sont détaillées dans **FONCTIONNALITES_NON_OPERATIONNELLES.md**. Le design system et les outils réellement employés sont décrits dans **DESIGN_SYSTEM.md**. Le modèle réutilisable livré est celui du dépôt Django ; aucun modèle installable Template Creator n’est annoncé.
