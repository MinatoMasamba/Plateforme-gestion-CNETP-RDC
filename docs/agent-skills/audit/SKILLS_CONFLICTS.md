# SKILLS_CONFLICTS.md — Chevauchements et complémentarités

## Principe directeur

Un **chevauchement n'est pas un conflit**. Plusieurs compétences peuvent couvrir un même domaine et être mobilisées **ensemble** quand elles se complètent. Les éventuelles contradictions se résolvent au cas par cas, selon le contexte réel, et non par une règle de précédence figée.

## Cartographie des chevauchements → complémentarités

| Domaine | Compétences concernées | Complémentarité à exploiter |
|---|---|---|
| Design UI | `cnetp-design`, `frontend-design`, `impeccable`, `ui-ux-pro-max`, `design`, `design-system`, `ui-styling`, `brand`, `emil-design-engineering`, `web-design-guidelines` | `cnetp-design`/`DESIGN.md` fixent l'identité et la palette ; `impeccable` pousse le niveau de finition ; `ui-ux-pro-max` fournit le répertoire de styles/palettes/icônes ; `web-design-guidelines` contrôle l'accessibilité. Combinaison fréquente. |
| Rédaction | `humanizer`, `humanizer-french`, `ux-writing`, `technical-writing`, `institutional-writing`, `internal-comms` | `institutional-writing` cadre le fond administratif ; `humanizer` sert de passe de relecture de ton ; `ux-writing` s'applique aux textes d'interface. |
| Tests | `webapp-testing` + 9 compétences CNE-ITP de test | `webapp-testing` fournit l'outillage Playwright ; les compétences CNE-ITP cadrent le métier (rôles, données, critères). |
| Flutter/Dart | 25 skills officiels + 9 compétences CNE-ITP | Les skills officiels portent la technique ; les compétences CNE-ITP aiguillent vers la parité web/Flutter et les conventions projet. |
| Documents | `docx`/`pdf`/`pptx`/`xlsx`/`doc-coauthoring` + 5 compétences CNE-ITP | Les skills externes exécutent ; les compétences CNE-ITP organisent (découpage, index, vérification, versionnage). |
| Debug / revue | `systematic-debugging`, `diagnosing-superpowers`, `receiving-code-review`, `requesting-code-review`, `ponytail` | Chacune apporte un angle : diagnostic de cause, réception de feedback, réduction de périmètre. |

## Résolution des contradictions réelles

Quand deux compétences prescrivent des démarches incompatibles (ex. choix d'animation, structure de composant), l'agent :

1. Relit le contexte réel : rôle, module, données, technologie, contraintes du projet.
2. Applique d'abord les règles non négociables du projet (sécurité, accessibilité, métier) issues de `AGENTS.md` et `CONTEXT_CNE_ITP.md`.
3. Choisit la démarche la plus adaptée au cas, sans qu'aucune compétence n'ait une préséance automatique.
4. Documente la décision si elle s'écarte d'une recommandation d'une compétence.

## Conclusion

Aucune contradiction bloquante n'a été détectée à l'audit. Les chevauchements recensés sont des **complémentarités** : la consigne est de les exploiter, pas de les éliminer.
