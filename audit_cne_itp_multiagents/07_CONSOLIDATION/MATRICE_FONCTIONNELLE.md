# MATRICE FONCTIONNELLE (par rôle)

Disponible : présent dans le code et monté. Testée : exécution vérifiée (voir `06_PREUVES`). Problème : anomalie principale. Priorité : P0-P3.

## Pôle 1 — Direction des Opérations
| Poste | Fonction attendue | Disponible | Testée | Problème | Priorité |
|---|---|---|---|---|---|
| 01 Coordonnateur principal | Tableau de bord, validation intro, transmission, instructions, arbitrage | Partiel | Non | Décision finale 409 ; transmission valeur/atomique ; arbitrage absent ; instructions 403 ; intro via TD sans examens | P0/P1 |
| 02 Coordonnateur adjoint | Mêmes pouvoirs + suppléance | Partiel | Non | Suppléance absente ; clone du principal ; audit croisé vide | P1/P2 |
| 03 Assistant exécutif | Réception, pièces, vote, demandes, notifications | Oui (cœur) | Oui (réception) | Bordereau absent ; pas de notif poste 11 ; approbation sans effet ; écart mobile | P1/P2 |

## Pôle 2 — Analyse et Ingénierie Documentaire
| Poste | Fonction attendue | Disponible | Testée | Problème | Priorité |
|---|---|---|---|---|---|
| 04 Veille ACGT | Références ISO, clauses, notes, décision | Backend seul | Non | Widget décision orphelin ; refs/comparaison/preuves absentes ; refus sans motif | P0/P2 |
| 05 Veille SG | Consultation, pas de décision | Oui (interdiction) | Non | Écran consultation absent ; affectation peut bloquer (403) | P2 |
| 06 Expert juridique | Toilettage légistique, réserves, historique | Partiel | Oui (avis ST) | Toilettage structuré absent ; coexistence v3/legacy ; lecture Legacy ouverte | P1/P2 |
| 07 Environnement | Matrice impacts, justificatifs, réserves | Backend seul | Non | Widget orphelin ; `impact_matrix` jamais alimentée ; refus bloquant | P0/P2 |
| 08 Planification | Chronogramme, jalons, retards, dépendances | Partiel | Non | Écrans P1 placeholders ; modèle daté absent ; widget orphelin | P1 |
| 09 Économie FONER | Matrice économique, hypothèses, pièces, décision | Backend seul | Non | Widget orphelin ; calcul cycle de vie absent ; pas de pièces | P0 |
| 10 Scientifique INBTP | Protocoles, avis, validation méthodologique | Backend seul | Non | Widget orphelin ; pas de protocole/version ; COMPLETED piège | P1/P2 |

## Pôle 3 — Logistique, Communication, Relations extérieures
| Poste | Fonction attendue | Disponible | Testée | Problème | Priorité |
|---|---|---|---|---|---|
| 11 GAF | Grand livre, écritures, justificatifs, états | Backend réel | Oui (backend) | UI fictive, boutons inertes, pas de saisie, justificatifs absents | P2 |
| 12 Enquêtes publiques | Contributions, réponses, décisions, preuves | Backend partiel | Non | Aucune UI/portail ; 2 failles P0 PII ; pas de PV/preuve | P0 |
| 13 Liaison FEC | Avis industriel, réserves, transmission | Backend partiel | Oui (sondes) | Écran supprimé ; conclusions non transmises ; transmission contournable | P0/P1 |
| 14 Communication | Annonces, publications, usagers, diffusion | Briques backend | Oui (dispatch) | Modules placeholder ; permissions asymétriques | P2 |

## Pôle 4 — Bureau d'Appui Technique et Numérique
| Poste | Fonction attendue | Disponible | Testée | Problème | Priorité |
|---|---|---|---|---|---|
| 15 SIG BEAU | Cartes, couches, consultation | Non | Non | Aucun module SIG ; `GEOSPATIAL` dead-end | P0/P1 |
| 16 SIG OVD | Idem, distinction BEAU | Non | Non | Identique à BEAU ; aucun droit spécifique | P0/P1 |
| 17 Opérateur de saisie (GED) | Indexation, versions, pièces, finalisation | Oui (solide) | Oui | Registre vote/PV/annexes/bordereau absents ; version décalée ; contournements B3/B4 | P1/P2 |
| 18 IT BTC | Administration, sauvegardes, incidents, journaux | Partiel | Oui (backup) | Restauration absente ; incidents/dispo non outillés ; console mockup | P1/P2 |
| 19 IT SG-ITP | Sécurité, restauration, continuité | Partiel | Oui (backup) | Idem 18 ; distinction IT nulle ; config .env ; déploiement défaillant | P1/P2 |

## Synthèse
- **Rôles opérationnels réels** : 03 (réception, cœur), 17 (GED), avec réserves ; 06 (avis ST) partiel.
- **Rôles bloqués par absence d'UI** : 04,07,09,10 (examens), 13 (FEC), 15/16 (SIG), 01/02 (arbitrage/décision finale/transmission).
- **Rôles backend-sans-interface** : 11 (comptabilité), 12 (enquête), 14 (communication), 18/19 (exploitation partielle).
