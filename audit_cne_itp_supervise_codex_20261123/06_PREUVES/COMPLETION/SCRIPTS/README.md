# Rejouer la recette navigateur isolée

Depuis la racine du dépôt, ajouter ce dossier et la racine du projet à PYTHONPATH, puis utiliser pytest avec les paramètres `-p django -p completion_network_guard --ds=cne_completion_settings --nomigrations`. Les fichiers `conftest.py` et les réglages fournis créent les identités et la base de test ; ne pas remplacer ces réglages par ceux de production.

Exemple (une recette à la fois) :

```bash
PYTHONPATH="$PWD/audit_cne_itp_supervise_codex_20261123/06_PREUVES/COMPLETION/SCRIPTS:$PWD" PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 mon_env/bin/python -m pytest -p django -p completion_network_guard --ds=cne_completion_settings --nomigrations audit_cne_itp_supervise_codex_20261123/06_PREUVES/COMPLETION/SCRIPTS/test_completion_after.py -q
```

Chrome/Playwright doivent déjà être disponibles. Aucune installation n’est effectuée par ces scripts. Les autres recettes sont `test_completion_invitation_browser.py` et `test_completion_communication_browser.py`. Les scripts baseline conservent la méthode historique de capture ; les rejouer sur le code courant ne recrée pas l’ancienne version.

Les services externes sont désactivés ; LiveKit réel n’est pas testé. Le serveur Django de recette et les écritures en base restent isolés. Les chemins de captures ciblent ce dossier de preuves, pas la production.
