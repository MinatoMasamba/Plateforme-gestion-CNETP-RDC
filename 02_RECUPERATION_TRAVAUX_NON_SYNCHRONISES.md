# 02 — Récupération des travaux non synchronisés

## Sources accessibles

Le clone local ne contenait :

- aucun stash ;
- aucun worktree parallèle ;
- aucun commit inaccessible détecté par `git fsck --unreachable --no-reflogs`.

Branches distantes examinées :

| Branche | État |
|---|---|
| `origin/claude/itp-phoenix-pm-response-iq42rz` | Non fusionnée; outils IA/référentiels locaux et enquête publique |
| `origin/claude/session-description-mEt44` | Non fusionnée; notification de rôles/brief experts |
| `origin/claude/serene-sagan-0bqx4s` | Contenue dans `main` |
| `origin/feature/consolidation-post-atelier-2026-11-30` | Contenue dans `main` |

## Décision

Aucune fusion automatique n’a été faite. Les fonctionnalités non intégrées ont été évaluées :

- l’enquête publique apportait des problèmes de confidentialité et n’a pas été reprise telle quelle ;
- les référentiels externes restent locaux/licenciés et le point 14 reste à préciser ;
- le brief de responsabilités est informatif, pas une habilitation.

## Limite déclarée

Les dépôts locaux, reflogs, stashes et ordinateurs auxquels ce poste n’a pas accès ne peuvent pas être audités. Leur responsable doit fournir un bundle ou une branche signée sans `push --force`.

## Risque résiduel

Un travail absent des références accessibles pourrait encore exister sur un autre ordinateur. Aucune perte n’est présumée, mais aucune exhaustivité externe ne peut être affirmée.
