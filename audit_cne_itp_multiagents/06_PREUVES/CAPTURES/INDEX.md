# INDEX DES CAPTURES UI

Captures desktop/mobile par rôle CTC. Les captures 01-15 proviennent de l'instance de capture anonymisée (générées durant l'audit) ; les captures 16-19 sont reprises du jeu `captures_ctc/par_role/` (mêmes rôles anonymisés). Toutes sont des preuves **VISIBLE** (rendu réel), mais la fidélité de style dépend du réseau (Tailwind/CDN chargés au runtime).

| Agent | Rôle | Fichiers |
|---|---|---|
| 01 | coordonnateur_principal | `01_coordonnateur_principal_{desktop,mobile}.png` |
| 02 | coordonnateur_adjoint | `02_coordonnateur_adjoint_{desktop,mobile}.png` |
| 03 | assistant_executif | `03_assistant_executif_{desktop,mobile}.png` |
| 04 | veille_acgt | `04_veille_acgt_{desktop,mobile,assignations}.png` |
| 05 | veille_sg | `05_veille_sg_{desktop,mobile,assignations}.png` |
| 06 | expert_juridique | `06_expert_juridique_{desktop,mobile}.png` |
| 07 | sauvegardes_ci | `07_sauvegardes_ci_{desktop,mobile}.png` |
| 08 | planification_recons | `08_planification_recons_{desktop,mobile,assignations}.png` |
| 09 | economiste_foner | `09_economiste_foner_{desktop,mobile}.png` |
| 10 | scientifique_inbtp | `10_scientifique_inbtp_{desktop,mobile,assignations}.png` |
| 11 | gaf | `11_gaf_{desktop,mobile}.png` |
| 12 | responsable_enquetes | `12_responsable_enquetes_{desktop,mobile}.png` |
| 13 | liaison_fec | `13_liaison_fec_{desktop,mobile}.png` |
| 14 | communicateur | `14_communicateur_{desktop,mobile}.png` |
| 15 | sig_beau | `15_sig_beau_{desktop,mobile}.png` |
| 16 | sig_ovd | `16_sig_ovd_{desktop,mobile}.png` |
| 17 | operateur_saisie | `17_operateur_saisie_{desktop,mobile}.png` |
| 18 | it_btc | `18_it_btc_{desktop,mobile}.png` |
| 19 | it_sg_itp | `19_it_sg_itp_{desktop,mobile}.png` |

## Limites
- Aucune capture d'un parcours d'examen complet (ISO/éco/juridique/FEC) : ces widgets sont orphelins, donc l'écran de décision n'est pas monté (confirmé CODE/VISIBLE).
- Serveur isolé sur base de capture anonymisée (`scripts/prepare_ctc_capture_db.py` → `/tmp/ctc_capture.sqlite3`), comptes fictifs `*.cnetp.local`, aucune donnée officielle.
- Aucun test navigateur automatisé de bout en bout validé sur la chaîne complète (voir `RESULTATS_TESTS/SYNTHESE_TESTS.md`).
