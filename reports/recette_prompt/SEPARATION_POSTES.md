# Séparation des interfaces par poste

Référence : `prompt`, complétée par la demande de casser l’interface uniforme.

Les chefs conservent une structure de supervision : accès aux outils de leur pôle, compteurs bornés au pôle, travail du jour, équipe et audit. Les membres utilisent désormais `member_workspace.html`, avec un atelier lié à leur poste.

| Poste | Accueil et priorité |
|---|---|
| 1–5 | Coordination : décisions et arbitrages |
| 6 | Réception et secrétariat de séance |
| 7 | Organisation des réunions et calendrier |
| 8 | Supervision planification et suivi |
| 9 | Suivi personnel, livrables et relances |
| 10 | Supervision documentaire, GED, PTN et consolidation |
| 11 | Atelier GED et file des dossiers éligibles |
| 12 | Registre PTN et fiches personnelles |
| 13–14 | Supervision juridique et financière commune aux deux co-chefs |
| 15–16 | Bureau comptable et écritures personnelles |
| 17 | Supervision appui et formation |
| 18 | Atelier technique, comptes et incidents |
| 19 | Bureau communication et relations usagers |

Les postes partageant la même fonction gardent la même structure, avec les données de leur titulaire. Les données et modules étrangers au poste sont filtrés côté serveur.

Vérification : 44 tests ciblés réussis (`test_st_space_isolation`, `test_st_spaces`, `test_st_matrix_v3`). Ruff et contrôle des espaces passent sur les fichiers concernés.

La conformité métier globale reste à terminer : les écrans signalés par `data-st-incomplete` ne constituent pas des modules opérationnels. Les captures antérieures au changement d’accueil ne valident pas la nouvelle structure. Ne pas confondre PASS de navigation et PASS métier.

## Recette après séparation

- Atelier PTN (poste 12) : PASS navigateur PC et mobile ; captures claires et sombres examinées dans `poste_ptn/ST-V3-12/`.
- Coordination : nouvelle structure examinée sur PC et mobile dans `postes_distincts/ST-V3-01/`. Correction supplémentaire : raccourcis mobiles en rangée défilante pour garder le travail du jour visible.
- La recapture Coordination a été interrompue (processus terminé avec code 143). Elle ne vaut pas PASS final.
- La recette complète des 19 nouveaux accueils reste ouverte. Les 38 PASS de `final2` concernent la structure antérieure et ne doivent pas être réutilisés pour certifier cette refonte.

**Décision globale : validation incomplète, aucun PASS global déclaré.**
