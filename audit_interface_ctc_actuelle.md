# audit_interface_ctc_actuelle

> **Précision du 11 décembre 2026 :** les 11 inclusions de vues d'attente sont conditionnelles selon le rôle ; elles ne sont pas toutes visibles pour chaque utilisateur. Les raccordements retrouvés dans le code ne prouvent pas un fonctionnement en production. Voir [la contre-vérification et le plan serveur](VERIFICATION_IMPLEMENTATION_AUDITS_DECEMBRE.md), notamment pour les examens, la finance, la communication et les migrations non appliquées localement.

> **Mise à jour du 11 décembre 2026 :** plusieurs composants d'attente ont été remplacés par des vues raccordées aux services existants. Planification, livrables et échéances lisent le workspace des tâches attribuées ; les examens sont limités aux revues du titulaire ; le registre financier alimente engagements/dépenses/états ; cotisations/jetons n'affichent que des agrégats historiques ; sauvegarde appelle le service SQLite déjà protégé par rôle. Les comptes restent en lecture seule, tandis que formation et relations usagers restent en préparation. Les captures desktop/mobile montrent un aperçu représentatif du composant de planification, avec données fictives ; le navigateur n'a pas exécuté les API sous session réelle. Voir [l'audit détaillé et ses limites](VERIFICATION_IMPLEMENTATION_AUDITS_DECEMBRE.md).

Date: 2026-12-10
Contexte: verification de l'interface CTC actuelle (UI, branchements API, modules actifs), a partir du code present.

## 1) Surface actuelle verifiee dans le code

Sources principales verifiees:
- [templates/ctc/app/app.html](templates/ctc/app/app.html)
- [templates/ctc/app/components/dashboard_module.html](templates/ctc/app/components/dashboard_module.html)
- [templates/ctc/app/components/dossiers_view.html](templates/ctc/app/components/dossiers_view.html)
- [templates/ctc/app/components/assignations_view.html](templates/ctc/app/components/assignations_view.html)
- [templates/static/js/post6-admin.js](templates/static/js/post6-admin.js)
- [templates/static/js/ged-workspace.js](templates/static/js/ged-workspace.js)
- [templates/static/js/legal-workspace.js](templates/static/js/legal-workspace.js)
- [api/v1/sidebar/views.py](api/v1/sidebar/views.py)

Constats quantifies:
- Composants CTC HTML detectes: 49
- Inclusions explicites de modules placeholder dans la page CTC: 11
- Endpoints API v1 appeles explicitement depuis la couche frontend CTC/ST: principalement ST notifications, ST reception/PV (poste 6), ST GED, ST legal, et messages

## 2) Ce qui est reellement operationnel aujourd'hui

### 2.1 Noyau operationnel
- Espace CTC principal charge avec routage de vues cote serveur.
- Tableau de bord CTC avec indicateurs, files d'attention et liens d'action.
- Vue dossiers normatifs avec filtrage, ouverture du lecteur et actions de reception/indexation/validation selon role.
- Vue assignations avec recherche, categorisation et redirection vers le traitement.
- Workspace reception admin (poste 6) raccorde API (catalogue, reception, pieces, enregistrement, historique, PV).
- Workspaces GED et juridique charges via scripts dedies, appeles sur endpoints ST.

### 2.2 Progression structurelle
- Les briques metier ST existent pour reception, GED, juridique, notifications.
- L'architecture est modulaire (composants + scripts specialises), ce qui facilite la livraison par lot.

## 3) État après le raccordement des vues

### Fonctionnalités raccordées aux sources existantes
- **Plan de travail, livrables, échéances/relances proposées :** lecture de `/api/v1/tasks/workspace/`, filtres côté interface et résultat borné aux tâches attribuées au compte. Aucun courriel ou rappel automatique n'est envoyé.
- **Pilotage des examens :** lecture des examens attribués à l'expert courant, avec état dépendant du rôle et ouverture du dossier. Pas de réaffectation nominative ni de pilotage collectif.
- **Engagements/dépenses et états :** vues séparées sur le registre financier existant, avec écriture en attente puis confirmation indépendante selon le mandat P3.
- **Cotisations/jetons :** lecture des agrégats historiques P3 uniquement ; pas de devise/règle de calcul unifiée ni de décision de paiement.
- **Comptes/accès :** affichage du compte et du périmètre actif, sans administration de droits.
- **Sauvegardes :** appel du point serveur existant, protégé par le droit d'administration système et limité à SQLite.

### Modules qui restent à concevoir et implémenter
- **Formation :** pas de registre de sessions, présences, évaluations ni règles d'accès raccordés.
- **Relations usagers :** pas de file de demandes, SLA, réponse et historique raccordés.
- **Incidents :** la sauvegarde ne constitue pas un registre de signalement, suivi et résolution d'incidents.
- **Reprise PostgreSQL :** la commande de sauvegarde de cet écran ne valide ni sauvegarde/restauration PostgreSQL, ni redémarrage applicatif complet.
- **Administration des comptes et réaffectation collective des examens :** restent exclues des vues en place tant que les autorités, circuits d'approbation et journaux de changement ne sont pas définis.

La validation visuelle a été effectuée sur un aperçu représentatif desktop/mobile avec données fictives. Elle confirme la hiérarchie, les espacements et le reflow du composant ; ce n'est pas une recette navigateur du CTC authentifié ni une validation de l'API par un navigateur.

## 4) Lecture de risque actuelle

Risque critique residuel (fonctionnel):
- Plusieurs parcours métier restent interrompus par les règles et services non implémentés listés ci-dessus, notamment formation, demandes usagers, incidents et restauration PostgreSQL.

Risque de gouvernance:
- Coexistence LEGACY / ST v3 / Phoenix a maintenir strictement coherente sur permissions, transitions et journalisation.

Risque UX:
- L'utilisateur peut voir des entrees de menu non livrees et considerer cela comme un bug si la priorisation n'est pas explicite par role.

## 5) Plan propose (execution pro 2027)

## Phase 0 - Stabilisation (48h)
1. Étiqueter les vues selon leur portée effective : opérationnelle, lecture seulement ou en préparation.
2. Raccorder les actions aux circuits métier approuvés, sans simuler des fonctions manquantes.
3. Ajouter télémétrie minimale (navigation + erreurs + action bloquée) pour prioriser selon usage réel.

## Phase 1 - Fermeture du parcours coeur
1. Completer le chainage Reception -> GED -> Juridique -> Transmission sans rupture de contexte.
2. Unifier les retours utilisateur (toasts, erreurs, confirmations) sur toutes les actions sensibles.
3. Ajouter tests d'integration cibles pour les 5 transitions critiques du parcours CTC.

## Phase 2 - Modules forte valeur
1. Livrer d'abord "Pilotage des examens" et "Alertes/relances" (impact direct delais/qualite).
2. Livrer ensuite "Plan de travail" + "Suivi livrables".
3. Garder "Relations usagers" et "Formation" en lot suivant apres stabilisation coeur.

## Phase 3 - Securite et conformite
1. Harmoniser toutes les permissions d'action serveur (pas seulement la visibilite UI).
2. Rejouer les tests des anomalies P1 documentees dans les audits consolides.
3. Ajouter verification CI sur transitions d'etat CTC et journalisation.

## Phase 4 - Experience metier
1. Vue "Mon poste aujourd'hui" deja en place: enrichir avec SLA, echeances et blocages actionnables.
2. Ajouter mode mobile explicitement recete pour CTC (tableaux, filtrage, actions).
3. Ajouter aide contextuelle par role directement dans chaque module actif.

## 6) KPI de succes proposes
- Taux de parcours CTC complet sans blocage >= 95%
- Delai median de traitement d'une assignation: -30%
- Erreurs action serveur (4xx/5xx metier): -50%
- Couverture tests parcours CTC critiques: >= 80%
- Modules annoncés comme opérationnels sans service métier complet : 0
