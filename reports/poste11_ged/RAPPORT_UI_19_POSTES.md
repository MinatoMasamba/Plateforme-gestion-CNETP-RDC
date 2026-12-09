# Vérification UI des 19 postes — cinq espaces

## Portée du contrôle

57 captures ont été produites sur copie SQLite préparée : desktop 1440×1000, tablette 820×1180, mobile 390×844. Chaque compte possède le mandat de son poste. Le contrôle vérifie le rendu, les titres, le menu, l’absence de débordement global, les erreurs JavaScript et un refus serveur sur un module interdit.

Les 19 planches de comparaison ont été visualisées. Les fichiers originaux restent dans `19_postes/ST-V3-XX/` ; les planches sont dans `19_postes/planches/`.

**Ce contrôle visuel ne constitue pas une recette métier complète des 19 postes.** Le parcours GED entre les postes 6, 10, 11 et la coordination possède sa recette distincte dans `RECETTE_POSTE11.md`.

## Résultats

| Poste | Fonction | Desktop | Tablette | Mobile | Refus serveur |
|---|---|---|---|---|---|
| ST-V3-01 | Coordonnateur du ST | Rendu OK | Rendu OK | Rendu OK | 403 attendu |
| ST-V3-02 | Coordonnateur du ST | Rendu OK | Rendu OK | Rendu OK | 403 attendu |
| ST-V3-03 | Coordonnateur du ST | Rendu OK | Rendu OK | Rendu OK | 403 attendu |
| ST-V3-04 | Coordonnateur du ST | Rendu OK | Rendu OK | Rendu OK | 403 attendu |
| ST-V3-05 | Coordonnateur du ST | Rendu OK | Rendu OK | Rendu OK | 403 attendu |
| ST-V3-06 | Assistant de direction et secrétaire de séance | Rendu OK | Rendu OK | Rendu OK | 403 attendu |
| ST-V3-07 | Chef de pôle Logistique | Rendu OK | Rendu OK | Rendu OK | 403 attendu |
| ST-V3-08 | Chef de pôle Planification et suivi | Rendu OK | Rendu OK | Rendu OK | 403 attendu |
| ST-V3-09 | Chargé du suivi et des indicateurs | Rendu OK | Rendu OK | Rendu OK | 403 attendu |
| ST-V3-10 | Chef du pôle Documentation, codification et PTN | Rendu OK | Rendu OK | Rendu OK | 403 attendu |
| ST-V3-11 | Gestionnaire GED (documents, codification, versions) | Rendu OK | Rendu OK | Rendu OK | 403 attendu |
| ST-V3-12 | Gestionnaire du registre des paramètres techniques nationaux | Rendu OK | Rendu OK | Rendu OK | 403 attendu |
| ST-V3-13 | Juriste, chef de pôle Juridique, administratif et financier | Rendu OK | Rendu OK | Rendu OK | 403 attendu |
| ST-V3-14 | Juriste, chef de pôle Juridique, administratif et financier | Rendu OK | Rendu OK | Rendu OK | 403 attendu |
| ST-V3-15 | Chargé administratif et financier | Rendu OK | Rendu OK | Rendu OK | 403 attendu |
| ST-V3-16 | Chargé administratif et financier | Rendu OK | Rendu OK | Rendu OK | 403 attendu |
| ST-V3-17 | Chef de pôle Appui techniques et Formation | Rendu OK | Rendu OK | Rendu OK | 403 attendu |
| ST-V3-18 | Chargé de l’appui techniques (informatique) | Rendu OK | Rendu OK | Rendu OK | 403 attendu |
| ST-V3-19 | Chargé de communication et relations usagers | Rendu OK | Rendu OK | Rendu OK | 403 attendu |

## Lecture des différences de poste

- Les cinq coordonnateurs partagent volontairement les mêmes missions et droits collégiaux ; leurs noms et actions restent distincts. Une différence de titulaire n’impose pas une interface métier artificiellement différente.
- Le poste 6 possède son poste administratif : réception, demandes, PV et registre.
- Le poste 7 présente l’organisation des réunions ; les postes 8 et 9 distinguent la supervision du suivi et le travail de préparation des indicateurs.
- Le poste 10 supervise le pôle 2 ; le poste 11 possède sa file et ses opérations GED personnelles ; le poste 12 travaille sur les PTN.
- Les postes 13 et 14 sont co-chefs et partagent les mêmes droits. Les postes 15 et 16 partagent la même fonction comptable, avec un historique personnel.
- Le poste 17 supervise le pôle 4 ; le poste 18 concerne l’appui informatique ; le poste 19 concerne la communication et les usagers.

Les composants communs assurent la cohérence visuelle. Les opérations, périmètres de données et pouvoirs de validation doivent rester définis par le poste et les services Django, sans réduction de permissions pour faciliter la présentation.

## Corrections et réserves

Dans le lot GED, les anciens écrans génériques ont été remplacés par la file et la fiche opérationnelles. Recherche, filtres, dépôt, versions, anomalies, compteurs et graphiques sont reliés aux données du serveur. Les petites valeurs de délai sont affichées en minutes ou heures ; une donnée absente reste non calculable. Le contraste du bouton principal et des textes bleus a été renforcé. Le formulaire de codification est désactivé pendant sa sauvegarde afin de ne pas perdre une saisie commencée trop tôt.

L’en-tête commun a été aligné sur la matrice fournie : République démocratique du Congo, Ministère des Infrastructures et Travaux publics, CNE-ITP, Secrétariat technique. Les premières captures des autres postes précèdent cette correction de texte ; le contrôle final du poste 11 couvre l’en-tête corrigé sur les trois formats.

Les fonctions non opérationnelles sont identifiées par écran dans `FONCTIONNALITES_NON_OPERATIONNELLES.md`. Les écrans où les données sont vides n’ont pas reçu des statistiques de démonstration pour remplir les cartes. Les dates et effectifs des captures sur copie préparée ne valent pas nomination effective des comptes de la base réelle.

La conformité des contrastes et les interactions sont vérifiées en détail pour le nouvel espace GED. Aucune certification globale d’accessibilité ni validation fonctionnelle globale des cinq espaces n’est revendiquée.
