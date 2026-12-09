# 01 — État de la version officielle

## Référence

- Dépôt : `MinatoMasamba/Plateforme-gestion-CNETP-RDC`
- Branche officielle : `main`
- État initial : `946dcb2f87146cbd7cf10a856c178518512004b5`
- Référence de l’audit précédent : `581276c90f5955261e48f10f209a201ea7bc2882`
- `main` et `origin/main` étaient synchronisés.

## Sauvegarde

Avant modification, un bundle complet et vérifié a été créé hors du dépôt :

`/root/.copilot/session-state/59aa35aecde644739c6a8ef3a907ae6a/files/main-official-946dcb2f.bundle`

`git bundle verify` a confirmé l’intégrité des références.

## Périmètre

L’audit porte sur l’intégralité du code officiel : Django, API, modèles, services, templates, permissions, migrations, Flutter et tests. Il ne s’est pas limité aux quatre derniers commits.

## État constaté

- Django `check` : aucune erreur.
- `makemigrations --check` : aucune migration modèle oubliée pour `governance`, `norms` et `validation`.
- Suite isolée finale intégrée : 824 tests réussis, 18 E2E désélectionnés, 7 sous-tests réussis.
- Aucune mise en production ni publication des correctifs n’a été effectuée.

## Modifications locales

Les correctifs et consolidations sont présents dans le worktree mais ne sont pas encore commités. Ils couvrent sécurité, transferts d’affectation, codification, circuit CTC, espace expert et simulation.

## Risque

Les migrations sur copie réelle, la restauration isolée et la recette SC-IT restent à valider avant décision de mise en production.
