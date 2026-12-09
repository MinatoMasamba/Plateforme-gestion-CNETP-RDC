# Contrôle de la base récupérée du serveur

Travail effectué directement sur `db.sqlite3`, à la demande de l’utilisateur.
Aucune nouvelle copie de base n’a été créée pour cet essai. Aucun serveur distant
n’a été contacté ou modifié.

## Résultat

Le contrôle du gestionnaire Django ne trouve aucune migration en attente et aucun
écart modèle/migration. Lors du lancement de cette vérification, les migrations
étaient déjà enregistrées comme appliquées : le journal indique « No migrations
to apply ». Ce passage ne constitue donc pas une nouvelle preuve de migration
à partir du schéma initial 0031.

La comparaison de toutes les lignes des 139 tables présentes au début du contrôle
ne trouve aucune perte. La bascule ST n’a modifié que les champs d’accès attendus,
en plus de l’ajout du référentiel et de ses traces. Elle a désactivé 28 anciennes
adhésions et retiré 3 indicateurs CTC. L’administration reste accessible.

| Donnée | Effectif final |
|---|---:|
| Utilisateurs conservés | 161 |
| Experts conservés | 160 |
| Normes conservées | 25 |
| Versions de normes conservées | 41 |
| Adhésions CTC historiques conservées | 28 |
| Adhésions CTC actives | 0 |
| Mandats ST v3 actifs | 0 |
| Comptes fictifs laissés par les essais | 0 |

## Contrôles fonctionnels

- Les 28 anciens comptes CTC ont perdu leur accès ; refus HTTP 403 vérifiés sur
  les comptes encore actifs.
- Admin : nouveaux postes consultables et anciens formulaires d’attribution refusés.
- Neuronne : simulation, attribution explicite sur comptes de test et refus des
  nominations par un non-administrateur.
- PTN : préparation, versions, confirmation par le chef et conflits HTTP 409.
- Finances : montants persistés, séparation des devises, confirmation par le
  co-chef et correspondance des totaux historiques avec la base.
- Annulation transactionnelle de toutes les données fictives vérifiée.

SQLite signale une intégrité correcte et zéro violation de clé étrangère, avant
et après les essais. Le WAL a été intégré dans le fichier principal par un
checkpoint réussi. Aucun titulaire réel n’a été nommé.

## Limites

La restauration n’a pas été testée, conformément à la consigne de ne pas créer
une autre copie. Les fichiers médias et documents privés absents de l’export
SQLite ne sont pas vérifiés. Le fonctionnement du service, les dépendances et
la configuration du serveur distant ne sont pas couverts par ce contrôle local.

Preuves détaillées : `report.json`, `migrations.log`, `model-check.log`.
