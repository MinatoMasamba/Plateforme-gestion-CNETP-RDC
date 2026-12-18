#!/usr/bin/env bash
# Crée ou vérifie les liens de découverte des compétences pour Claude Code et Deep Code.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SKILLS_DIR="$ROOT/.agents/skills"
TARGETS=(".claude/skills" ".deepcode/skills")
MODE="apply"

usage() {
  cat <<'EOF'
Usage: scripts/setup_agent_skills.sh [--check]

  (sans option)  crée ou rafraîchit les liens symboliques par skill
  --check        vérifie les liens sans modifier le dépôt
  -h, --help     affiche cette aide
EOF
}

for arg in "$@"; do
  case "$arg" in
    --check) MODE="check" ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Option inconnue : $arg" >&2; usage >&2; exit 2 ;;
  esac
done

if [ ! -d "$SKILLS_DIR" ]; then
  echo "ERREUR: $SKILLS_DIR est introuvable" >&2
  exit 1
fi

mapfile -t SKILLS < <(
  find "$SKILLS_DIR" -mindepth 1 -maxdepth 1 -type d -not -name '.*' \
    -exec test -f '{}/SKILL.md' ';' -printf '%f\n' | sort
)

if [ "${#SKILLS[@]}" -eq 0 ]; then
  echo "ERREUR: aucune compétence trouvée dans $SKILLS_DIR" >&2
  exit 1
fi

errors=0
created=0
updated=0
removed=0
checked=0

for rel_target in "${TARGETS[@]}"; do
  target="$ROOT/$rel_target"
  if [ "$MODE" = "apply" ]; then
    mkdir -p "$target"
  elif [ ! -d "$target" ]; then
    echo "ERREUR: dossier de liens manquant : $rel_target" >&2
    errors=$((errors + 1))
    continue
  fi

  for name in "${SKILLS[@]}"; do
    skill_dir="$SKILLS_DIR/$name"
    link="$target/$name"
    rel_link="$(python3 -c 'import os, sys; print(os.path.relpath(sys.argv[1], sys.argv[2]))' "$skill_dir" "$target")"

    if [ "$MODE" = "check" ]; then
      checked=$((checked + 1))
      if [ ! -L "$link" ]; then
        echo "MANQUANT: $rel_target/$name" >&2
        errors=$((errors + 1))
        continue
      fi
      actual="$(readlink -f "$link" || true)"
      expected="$(readlink -f "$skill_dir" || true)"
      if [ "$actual" != "$expected" ]; then
        echo "CIBLE INCORRECTE: $rel_target/$name -> ${actual:-?}" >&2
        errors=$((errors + 1))
      fi
      continue
    fi

    if [ -L "$link" ]; then
      current="$(readlink "$link" || true)"
      if [ "$current" = "$rel_link" ]; then
        continue
      fi
      ln -sfn "$rel_link" "$link"
      updated=$((updated + 1))
    elif [ -e "$link" ]; then
      echo "ERREUR: $rel_target/$name existe et n'est pas un lien symbolique" >&2
      errors=$((errors + 1))
    else
      ln -s "$rel_link" "$link"
      created=$((created + 1))
    fi
  done

  # Supprime les liens orphelins (les copies réelles sont signalées en vérification).
  for entry in "$target"/*; do
    [ -e "$entry" ] || [ -L "$entry" ] || continue
    name="$(basename "$entry")"
    if [ ! -f "$SKILLS_DIR/$name/SKILL.md" ]; then
      if [ -L "$entry" ]; then
        if [ "$MODE" = "apply" ]; then
          rm -f "$entry"
          removed=$((removed + 1))
        else
          echo "ORPHELIN: $rel_target/$name" >&2
          errors=$((errors + 1))
        fi
      elif [ "$name" != ".gitkeep" ]; then
        echo "ERREUR: $rel_target/$name n'est pas un lien symbolique" >&2
        errors=$((errors + 1))
      fi
    fi
  done
done

if [ "$MODE" = "check" ]; then
  echo "Liens vérifiés : $checked"
else
  echo "Compétences : ${#SKILLS[@]} | créés : $created | mis à jour : $updated | orphelins supprimés : $removed"
fi

if [ "$errors" -gt 0 ]; then
  echo "Échec: $errors erreur(s)" >&2
  exit 1
fi
exit 0
