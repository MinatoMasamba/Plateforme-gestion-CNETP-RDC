# Statuts d'une norme et leur signification

Statuts disponibles sur une norme (`Norme.status`).

| Statut | Libellé | Signification |
|---|---|---|
| `DRAFT` | Brouillon | Projet en cours de rédaction, pas encore engagé dans le circuit. |
| `INTERNAL_REVIEW` | En révision interne | Dossier pris en charge par la CTC (réception, indexation, examens internes). |
| `CTM_REVIEW` | Soumis au CTM | Dossier transmis à la sous-commission technique (CTM) pour examen. |
| `LEGISTIC_REVIEW` | Toilettage légistique | Vérification de la rédaction normative, de la terminologie et de la conformité juridique. |
| `PUBLIC_INQUIRY` | En enquête publique | Consultation publique ouverte (observations des parties prenantes). |
| `PILOTAGE_REVIEW` | Validation Comité Pilotage | Dossier transmis au COPIL pour examen et validation. |
| `FINAL_REVIEW` | En révision finale | Dernières vérifications avant adoption. |
| `ADOPTED` | Adopté | Norme approuvée par l'autorité compétente. |
| `HOMOLOGATED` | Homologué | Adoption formalisée par l'acte d'homologation. |
| `PUBLISHED` | Publié au JO | Norme publiée au Journal Officiel, opposable. |
| `ARCHIVED` | Archivé | Norme retirée du circuit actif, conservée pour historique. |

Un statut décrit l'**avancement macro** de la norme ; l'étape CTC (`CTCProcessus.current_stage`) décrit sa position fine dans le circuit interne :

`RECEPTION` → `GEOSPATIAL` → `MULTI_REVIEW` → `INDUSTRIAL` → `SIGNED_OUT`

## Circuit de validation (Manuel organisationnel CNETP 2026)

Source : `doc/22-05-2026 MANUEL ORGANISATIONNEL CNETP 2026 validépdf (1).pdf`.

### Processus séquentiel des sous-commissions (Article 12, page 5)

1. Compilation de la documentation
2. Analyse et traitement
3. Rédaction de l'avant-projet
4. Discussion et stabilisation du projet de norme
5. Lancement de l'enquête publique nationale
6. Réintégration des amendements du public
7. Soumission pour homologation en plénière

### Circuit fermé de validation légale (section 5.4, page 9)

1. **Production de base** : la sous-commission transmet la version corrigée post-enquête à la Cellule Technique de Coordination (CTC).
2. **Vérification de forme** : CTC (Pôle d'Analyse Documentaire + légistes) → toilettage textuel et réglementaire du projet.
3. **Contrôle de conformité stratégique** : Comité de Pilotage Élargi (budgets, chronogramme, politiques publiques).
4. **Adoption plénière** : Assemblée Plénière de la Commission (consensus ou majorité qualifiée).
5. **Sanction et homologation** : le Ministre des ITP signe l'Arrêté d'Homologation, ordonnant l'insertion au Référentiel National Obligatoire ; la Commission Nationale des Normes est saisie pour la publication au Journal Officiel et l'inscription ISO.

### Correspondance entre les jalons du manuel et les statuts

| Jalon du manuel | Statut correspondant |
|---|---|
| Compilation → discussion/stabilisation | `DRAFT` |
| Réception et vérifications CTC | `INTERNAL_REVIEW` |
| Examen de la sous-commission | `CTM_REVIEW` |
| Toilettage des légistes | `LEGISTIC_REVIEW` |
| Enquête publique + amendements | `PUBLIC_INQUIRY` |
| Contrôle du COPIL | `PILOTAGE_REVIEW` |
| Contrôles finaux | `FINAL_REVIEW` |
| Adoption en plénière | `ADOPTED` |
| Arrêté d'homologation | `HOMOLOGATED` |
| Publication JO / ISO | `PUBLISHED` |
| Retrait (hors manuel) | `ARCHIVED` |

> Le manuel décrit le circuit métier mais n'énumère pas les 11 codes de statut ; cette correspondance est une projection sur les statuts définis ci-dessus et dans le PDF V2.

Voir aussi : `CNE_ITP_Cycle_Complet_Normes_et_Rapports_V2.pdf`.

https://chatgpt.com/s/w_6ae21dd7facc8191bd18653dc7bf1eeb


Mission bien reçue et parfaitement comprise. En tant que coordinateur technique de cette simulation pour la **CNE-ITP**, je prends en charge la conception, le développement et l'exécution de ce scénario grandeur nature portant sur les **25 projets de normes**, leurs **75 versions documentaires** et l'ensemble du cycle de vie normatif à travers les trois espaces clés (**Expert**, **CTC** et **COPIL**).

Voici la feuille de route et l'architecture technique que je mets immédiatement en place pour garantir une simulation rigoureuse, traçable et totalement isolée.

---

## 🛡️ 1. Protocole de Sécurité & Environnement Sandbox

Avant toute manipulation, le cadre d'exécution garantit l'intégrité absolue de la production :

* **Isolation complète :** Création d'une base de données de démonstration dédiée (sandbox) avec un jeu de données indépendant et anonymisé.
* **Marquage systématique :** Tous les dossiers, versions, actes et décisions générés porteront la mention explicite : `« SIMULATION — SANS VALEUR OFFICIELLE »`.
* **Idempotence :** Les scripts et commandes de peuplement sont conçus pour être réexécutables sans risque de création de doublons.
* **Zéro notification externe :** Désactivation de toute passerelle d'e-mails, SMS ou webhooks vers des canaux de communication réels.

---

## 🏗️ 2. Architecture des 25 Normes & des 3 Versions Documentaires

La simulation couvrira l'intégralité des 11 statuts de la plateforme et répartira les 25 dossiers (de `NCD 001` à `NCD 603`) selon leur état d'avancement cible (publié, homologué, en cours d'examen, COPIL, CTM, enquête publique, révision, brouillon, archivé).

Chaque dossier disposera de **trois versions documentaires distinctes et cohérentes** :

1. **V1 (Avant-projet technique) :** Rédigé par les experts, intégrant des anomalies pédagogiques réalistes (incohérences terminologiques, tableaux incomplets, hypothèses économiques à valider).
2. **V2 (Projet consolidé) :** Résultat des contributions, des commentaires traités, des votes enregistrés et de la justification des modifications.
3. **V3 (Version contrôlée / de travail) :** Reflet fidèle de l'état atteint dans le scénario (qu'il s'agisse d'un arrêt en révision interne, d'un dossier en examen CTC ou d'une version définitive validée).

---

## 🔄 3. Simulation des Trois Espaces & des Rôles

Le parcours utilisateur sera simulé via les services applicatifs natifs (et non par des modifications directes en base) pour tester la robustesse des règles de gestion :

* **Espace Expert :** Affectation aux sous-commissions et groupes de travail, rédaction par section, remontée d'observations, et enregistrement des votes (favoris, défavorables, abstentions) selon les règles de quorum.
* **Circuit CTC (Les 5 étapes) :**
1. *Réception* (Assistant exécutif, Opérateur de saisie, Coordonnateur).
2. *Contrôle Géospatial* (SIG BEAU / OVD pour les dossiers cartographiques pertinents).
3. *Examens Spécialisés* (ISO/Veille, Légistique, Environnement, Économie FONER, Planification, Scientifique INBTP).
4. *Consultation Industrielle* (Liaison FEC).
5. *Transmission au Pilotage* (Vérification des conditions de complétude).


* **Espace COPIL :** Réception des dossiers transmis, examen des avis de la CTC, consignation des décisions (adoption, homologation, publication fictives ou renvoi pour correction).

---

## 📊 4. Registre et Rapports de Restitution

À l'issue de l'exécution, un rapport complet sera délivré, structuré par rôle, comprenant :

* Le nombre de tâches traitées, documents produits et avis émis.
* Les dossiers acceptés, retournés ou bloqués.
* Les routes, services et preuves associés dans la base de données.
* Un bilan des fonctionnalités absentes ou partiellement opérationnelles (notamment les limites documentées du module financier ou de communication).

---



{
  "simulation": "CNE-ITP",
  "watermark": "SIMULATION — SANS VALEUR OFFICIELLE",
  "total_projets": 25,
  "total_versions": 75,
  "projets_normes": [
    {
      "reference": "NCD 001",
      "titre": "Terminologie générale des infrastructures et travaux publics",
      "domaine": "Socle commun",
      "statut_final": "Publié",
      "versions": [
        {"version": "V1", "type": "Avant-projet technique", "contenu": "Terminologie initiale avec anomalies terminologiques et divergences d'harmonisation.", "auteur": "Expert Socle Commun"},
        {"version": "V2", "type": "Projet consolidé", "contenu": "Intégration des corrections apportées après observations du comité de lecture.", "auteur": "Secrétariat Technique CTC"},
        {"version": "V3", "type": "Version contrôlée", "contenu": "Version définitive validée avant publication officielle fictive.", "auteur": "Coordonnateur Principal"}
      ]
    },
    {
      "reference": "NCD 002",
      "titre": "Unités de mesure, tolérances et présentation des résultats d'essais",
      "domaine": "Socle commun",
      "statut_final": "Archivé",
      "versions": [
        {"version": "V1", "type": "Avant-projet technique", "contenu": "Spécification initiale des unités métriques et des tolérances d'essai.", "auteur": "Expert Socle Commun"},
        {"version": "V2", "type": "Projet consolidé", "contenu": "Mise à jour avec les tableaux de tolérances harmonisés.", "auteur": "Secrétariat Technique CTC"},
        {"version": "V3", "type": "Version contrôlée", "contenu": "Version archivée suite à l'obsolescence des méthodes de référence.", "auteur": "Coordonnateur Adjoint"}
      ]
    },
    {
      "reference": "NCD 003",
      "titre": "Échantillonnage et identification des matériaux de construction",
      "domaine": "Socle commun",
      "statut_final": "Révision interne",
      "versions": [
        {"version": "V1", "type": "Avant-projet technique", "contenu": "Procédures d'échantillonnage de base avec lacunes sur les granulats légers.", "auteur": "Expert Socle Commun"},
        {"version": "V2", "type": "Projet consolidé", "contenu": "Ajout des protocoles de prélèvement pour sols traités.", "auteur": "Secrétariat Technique CTC"},
        {"version": "V3", "type": "Version contrôlée", "contenu": "Version de travail en cours de révision par les sous-commissions.", "auteur": "Expert Technique"}
      ]
    },
    {
      "reference": "NCD 004",
      "titre": "Exigences de traçabilité des essais en laboratoire",
      "domaine": "Socle commun",
      "statut_final": "Adopté",
      "versions": [
        {"version": "V1", "type": "Avant-projet technique", "contenu": "Exigences de traçabilité des fiches d'essais en laboratoire.", "auteur": "Expert Socle Commun"},
        {"version": "V2", "type": "Projet consolidé", "contenu": "Intégration des registres numériques obligatoires.", "auteur": "Secrétariat Technique CTC"},
        {"version": "V3", "type": "Version contrôlée", "contenu": "Version adoptée par le processus CTC.", "auteur": "Coordonnateur Principal"}
      ]
    },
    {
      "reference": "NCD 101",
      "titre": "Dimensionnement des chaussées souples et semi-rigides",
      "domaine": "Transports",
      "statut_final": "Publié",
      "versions": [
        {"version": "V1", "type": "Avant-projet technique", "contenu": "Modèle de dimensionnement initial avec incohérence sur les coefficients de trafic.", "auteur": "Expert Transports"},
        {"version": "V2", "type": "Projet consolidé", "contenu": "Ajustement des abaques de calcul et correction des coefficients.", "auteur": "Secrétariat Technique CTC"},
        {"version": "V3", "type": "Version contrôlée", "contenu": "Version validée et publiée.", "auteur": "COPIL Transports"}
      ]
    },
    {
      "reference": "NCD 102",
      "titre": "Signalisation routière et dispositifs de sécurité",
      "domaine": "Transports",
      "statut_final": "Homologué",
      "versions": [
        {"version": "V1", "type": "Avant-projet technique", "contenu": "Spécifications de signalisation horizontale et verticale.", "auteur": "Expert Transports"},
        {"version": "V2", "type": "Projet consolidé", "contenu": "Intégration des normes de rétroréflexion.", "auteur": "Secrétariat Technique CTC"},
        {"version": "V3", "type": "Version contrôlée", "contenu": "Version homologuée.", "auteur": "Comité de Pilotage"}
      ]
    },
    {
      "reference": "NCD 103",
      "titre": "Inspection et entretien des ponts routiers",
      "domaine": "Transports",
      "statut_final": "COPIL",
      "versions": [
        {"version": "V1", "type": "Avant-projet technique", "contenu": "Protocoles d'inspection visuelle et non destructive des tabliers.", "auteur": "Expert Ouvrages d'Art"},
        {"version": "V2", "type": "Projet consolidé", "contenu": "Consolidation des grilles de cotation des désordres.", "auteur": "Secrétariat Technique CTC"},
        {"version": "V3", "type": "Version contrôlée", "contenu": "Version transmise pour examen final au COPIL.", "auteur": "Coordonnateur Principal"}
      ]
    },
    {
      "reference": "NCD 104",
      "titre": "Exigences techniques des plateformes ferroviaires",
      "domaine": "Transports",
      "statut_final": "CTM",
      "versions": [
        {"version": "V1", "type": "Avant-projet technique", "contenu": "Prescriptions de portance et de drainage des sous-couches ferroviaires.", "auteur": "Expert Ferroviaire"},
        {"version": "V2", "type": "Projet consolidé", "contenu": "Traitement des commentaires des exploitants ferroviaires.", "auteur": "Secrétariat Technique CTC"},
        {"version": "V3", "type": "Version contrôlée", "contenu": "Version au stade CTM (Comité Technique Mixte).", "auteur": "Secrétariat CTM"}
      ]
    },
    {
      "reference": "NCD 105",
      "titre": "Drainage des routes et ouvrages de franchissement",
      "domaine": "Transports",
      "statut_final": "Enquête publique",
      "versions": [
        {"version": "V1", "type": "Avant-projet technique", "contenu": "Calculs de dimensionnement hydrologique et dimensionnement des fossés.", "auteur": "Expert Hydraulique Routière"},
        {"version": "V2", "type": "Projet consolidé", "contenu": "Révision des débits de projets décennaux et centennaux.", "auteur": "Secrétariat Technique CTC"},
        {"version": "V3", "type": "Version contrôlée", "contenu": "Version soumise à enquête publique.", "auteur": "Responsable Enquêtes"}
      ]
    },
    {
      "reference": "NCD 201",
      "titre": "Reconnaissances géotechniques et rapports de sols",
      "domaine": "Géotechnique",
      "statut_final": "Révision finale",
      "versions": [
        {"version": "V1", "type": "Avant-projet technique", "contenu": "Campagnes de sondage pressiométrique et carottage.", "auteur": "Expert Géotechnicien"},
        {"version": "V2", "type": "Projet consolidé", "contenu": "Harmonisation des classifications G1 à G5.", "auteur": "Secrétariat Technique CTC"},
        {"version": "V3", "type": "Version contrôlée", "contenu": "Version en révision finale avant validation CTC.", "auteur": "Expert Juridique / Scientifique"}
      ]
    },
    {
      "reference": "NCD 202",
      "titre": "Prévention et traitement de l'érosion ravinante",
      "domaine": "Géotechnique",
      "statut_final": "COPIL",
      "versions": [
        {"version": "V1", "type": "Avant-projet technique", "contenu": "Techniques de bio-ingénierie et gabions pour talus instables.", "auteur": "Expert Géotechnicien"},
        {"version": "V2", "type": "Projet consolidé", "contenu": "Ajustement des critères de dimensionnement des risbermes.", "auteur": "Secrétariat Technique CTC"},
        {"version": "V3", "type": "Version contrôlée", "contenu": "Dossier instruit et transmis au COPIL.", "auteur": "Coordonnateur Principal"}
      ]
    },
    {
      "reference": "NCD 203",
      "titre": "Contrôle du compactage des remblais",
      "domaine": "Géotechnique",
      "statut_final": "Légistique",
      "versions": [
        {"version": "V1", "type": "Avant-projet technique", "contenu": "Contrôles par densitomètre à membrane et essais Proctor.", "auteur": "Expert Géotechnicien"},
        {"version": "V2", "type": "Projet consolidé", "contenu": "Intégration des méthodes dynaplaque et pénétromètre dynamique.", "auteur": "Secrétariat Technique CTC"},
        {"version": "V3", "type": "Version contrôlée", "contenu": "Version en cours de contrôle légistique.", "auteur": "Expert Juridique"}
      ]
    },
    {
      "reference": "NCD 204",
      "titre": "Conception et contrôle des fondations superficielles",
      "domaine": "Géotechnique",
      "statut_final": "Brouillon",
      "versions": [
        {"version": "V1", "type": "Avant-projet technique", "contenu": "Ébauche des règles de calcul de portance des semelles filantes et isolées.", "auteur": "Expert Géotechnicien"},
        {"version": "V2", "type": "Projet consolidé", "contenu": "Ajout des notes sur le poinçonnement et les tassements différentiels.", "auteur": "Secrétariat Technique CTC"},
        {"version": "V3", "type": "Version contrôlée", "contenu": "Version brouillon de travail initial.", "auteur": "Expert Géotechnique"}
      ]
    },
    {
      "reference": "NCD 301",
      "titre": "Contrôle qualité des ouvrages hydrauliques",
      "domaine": "Ouvrages hydrauliques",
      "statut_final": "Adopté",
      "versions": [
        {"version": "V1", "type": "Avant-projet technique", "contenu": "Essais d'étanchéité et épreuves de charge des barrages et bassins.", "auteur": "Expert Hydraulique"},
        {"version": "V2", "type": "Projet consolidé", "contenu": "Intégration des exigences de sécurité piézométrique.", "auteur": "Secrétariat Technique CTC"},
        {"version": "V3", "type": "Version contrôlée", "contenu": "Version adoptée.", "auteur": "Coordonnateur Principal"}
      ]
    },
    {
      "reference": "NCD 302",
      "titre": "Gestion technique des réseaux d'assainissement",
      "domaine": "Ouvrages hydrauliques",
      "statut_final": "Enquête publique",
      "versions": [
        {"version": "V1", "type": "Avant-projet technique", "contenu": "Règles de pose et pentes minimales pour canalisations gravitaires.", "auteur": "Expert Assainissement"},
        {"version": "V2", "type": "Projet consolidé", "contenu": "Consolidation des prescriptions de curage et inspection télévisée.", "auteur": "Secrétariat Technique CTC"},
        {"version": "V3", "type": "Version contrôlée", "contenu": "Version en cours d'enquête publique.", "auteur": "Responsable Enquêtes"}
      ]
    },
    {
      "reference": "NCD 303",
      "titre": "Dimensionnement des ouvrages de drainage urbain",
      "domaine": "Ouvrages hydrauliques",
      "statut_final": "CTM",
      "versions": [
        {"version": "V1", "type": "Avant-projet technique", "contenu": "Méthode rationnelle et bassins de rétention d'orage.", "auteur": "Expert Hydrologue"},
        {"version": "V2", "type": "Projet consolidé", "contenu": "Ajustement des coefficients de ruissellement urbain.", "auteur": "Secrétariat Technique CTC"},
        {"version": "V3", "type": "Version contrôlée", "contenu": "Version soumise au CTM.", "auteur": "Secrétariat CTM"}
      ]
    },
    {
      "reference": "NCD 401",
      "titre": "Réseaux de voirie et espaces publics urbains",
      "domaine": "Voirie urbaine",
      "statut_final": "Révision interne",
      "versions": [
        {"version": "V1", "type": "Avant-projet technique", "contenu": "Gabarits de voirie, profils en travers type et zones 30.", "auteur": "Expert Urbaniste"},
        {"version": "V2", "type": "Projet consolidé", "contenu": "Intégration des espaces cyclables et cheminements piétons.", "auteur": "Secrétariat Technique CTC"},
        {"version": "V3", "type": "Version contrôlée", "contenu": "Version en révision interne par les groupes de travail.", "auteur": "Expert Voirie"}
      ]
    },
    {
      "reference": "NCD 402",
      "titre": "Gestion des eaux pluviales en milieu urbain",
      "domaine": "Voirie urbaine",
      "statut_final": "Révision finale",
      "versions": [
        {"version": "V1", "type": "Avant-projet technique", "contenu": "Techniques alternatives d'infiltration et noues paysagères.", "auteur": "Expert Voirie"},
        {"version": "V2", "type": "Projet consolidé", "contenu": "Clarification des rejets en milieu récepteur.", "auteur": "Secrétariat Technique CTC"},
        {"version": "V3", "type": "Version contrôlée", "contenu": "Version en révision finale.", "auteur": "Coordonnateur Adjoint"}
      ]
    },
    {
      "reference": "NCD 403",
      "titre": "Coordination des réseaux enterrés en voirie",
      "domaine": "Voirie urbaine",
      "statut_final": "CTM",
      "versions": [
        {"version": "V1", "type": "Avant-projet technique", "contenu": "Règles de cofinancement, de tranchées communes et de géo-détection.", "auteur": "Expert Réseaux Divers"},
        {"version": "V2", "type": "Projet consolidé", "contenu": "Intégration des cahiers des charges des concessionnaires.", "auteur": "Secrétariat Technique CTC"},
        {"version": "V3", "type": "Version contrôlée", "contenu": "Version validée pour examen CTM.", "auteur": "Secrétariat CTM"}
      ]
    },
    {
      "reference": "NCD 501",
      "titre": "Études d'impact environnemental et social des infrastructures",
      "domaine": "Environnement",
      "statut_final": "COPIL",
      "versions": [
        {"version": "V1", "type": "Avant-projet technique", "contenu": "Cadre d'évaluation des impacts biophysiques et socio-économiques.", "auteur": "Expert Environnementaliste"},
        {"version": "V2", "type": "Projet consolidé", "contenu": "Ajout des plans de gestion des compensations et expropriations.", "auteur": "Secrétariat Technique CTC"},
        {"version": "V3", "type": "Version contrôlée", "contenu": "Version transmise au COPIL avec avis des sauvegardes CI.", "auteur": "Sauvegardes CI"}
      ]
    },
    {
      "reference": "NCD 502",
      "titre": "Gestion des déchets de chantier",
      "domaine": "Environnement",
      "statut_final": "Enquête publique",
      "versions": [
        {"version": "V1", "type": "Avant-projet technique", "contenu": "Tri sélectif, traçabilité et valorisation des inertes du BTP.", "auteur": "Expert Déchets"},
        {"version": "V2", "type": "Projet consolidé", "contenu": "Intégration du bordereau de suivi des déchets (BSD).", "auteur": "Secrétariat Technique CTC"},
        {"version": "V3", "type": "Version contrôlée", "contenu": "Version mise en enquête publique.", "auteur": "Responsable Enquêtes"}
      ]
    },
    {
      "reference": "NCD 503",
      "titre": "Réhabilitation environnementale des sites de travaux",
      "domaine": "Environnement",
      "statut_final": "Archivé",
      "versions": [
        {"version": "V1", "type": "Avant-projet technique", "contenu": "Remise en état des emprunts de matériaux et bases vie.", "auteur": "Expert Environnement"},
        {"version": "V2", "type": "Projet consolidé", "contenu": "Ajout des critères de revégétalisation endémique.", "auteur": "Secrétariat Technique CTC"},
        {"version": "V3", "type": "Version contrôlée", "contenu": "Version archivée et remplacée par la mise à jour sectorielle.", "auteur": "Coordonnateur Principal"}
      ]
    },
    {
      "reference": "NCD 601",
      "titre": "Sécurité et qualité d'exécution des bâtiments publics",
      "domaine": "Bâtiment",
      "statut_final": "Légistique",
      "versions": [
        {"version": "V1", "type": "Avant-projet technique", "contenu": "Règles générales de construction et contrôle parasismique initial.", "auteur": "Expert Bâtiment INBTP"},
        {"version": "V2", "type": "Projet consolidé", "contenu": "Amélioration des dispositions contre l'incendie.", "auteur": "Secrétariat Technique CTC"},
        {"version": "V3", "type": "Version contrôlée", "contenu": "Version soumise au contrôle légistique.", "auteur": "Expert Juridique"}
      ]
    },
    {
      "reference": "NCD 602",
      "titre": "Accessibilité des bâtiments et équipements publics",
      "domaine": "Bâtiment",
      "statut_final": "Révision interne",
      "versions": [
        {"version": "V1", "type": "Avant-projet technique", "contenu": "Normes de pentes pour rampes, ascenseurs et cheminements PMR.", "auteur": "Expert Accessibilité"},
        {"version": "V2", "type": "Projet consolidé", "contenu": "Correction des largeurs de portes et de signalétique tactile.", "auteur": "Secrétariat Technique CTC"},
        {"version": "V3", "type": "Version contrôlée", "contenu": "Version en cours de révision interne.", "auteur": "Scientifique INBTP"}
      ]
    },
    {
      "reference": "NCD 603",
      "titre": "Entretien préventif des bâtiments administratifs",
      "domaine": "Bâtiment",
      "statut_final": "Brouillon",
      "versions": [
        {"version": "V1", "type": "Avant-projet technique", "contenu": "Calendrier des vérifications techniques des structures et installations.", "auteur": "Expert Maintenance"},
        {"version": "V2", "type": "Projet consolidé", "contenu": "Intégration des fiches de maintenance HVAC et étanchéité.", "auteur": "Secrétariat Technique CTC"},
        {"version": "V3", "type": "Version contrôlée", "contenu": "Version brouillon initiale consolidée.", "auteur": "Expert Bâtiment"}
      ]
    }
  ]
}
