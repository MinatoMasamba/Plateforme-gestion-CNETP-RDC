#!/usr/bin/env bash
# Lanceur de vérifications CNE-ITP.
#
# Objectif : pouvoir toujours lancer check / migrations / tests même quand le
# dépôt est sur un système de fichiers instable (I/O transitoires), sans écrire
# de __pycache__ dans le dépôt et sans dépendre d'un venv corrompu.
#
# Usage :
#   scripts/run_checks.sh check                 # manage.py check
#   scripts/run_checks.sh migcheck [app]        # makemigrations --check
#   scripts/run_checks.sh test [args pytest]    # pytest (ciblé ou global)
#   scripts/run_checks.sh pytest [args pytest]  # alias
#
# Variables :
#   CNETP_PYTHON      interpréteur à utiliser en priorité
#   CNETP_TEST_WORK   dossier de travail (défaut /tmp/cnetp_test)
#   CNETP_MIG_APP     app vérifiée par migcheck (défaut simulation)
set -uo pipefail

cd "$(dirname "$0")/.." || exit 2

WORK="${CNETP_TEST_WORK:-/tmp/cnetp_test}"
mkdir -p "$WORK/appstore" "$WORK/media" "$WORK/pycache"

export DJANGO_SETTINGS_MODULE="${DJANGO_SETTINGS_MODULE:-config.settings_test}"
export PYTHONDONTWRITEBYTECODE=1
export APPSTORE_PACKAGES_ROOT="$WORK/appstore"
export MEDIA_ROOT="$WORK/media"

# Paquets natifs aarch64 installés hors venv (psycopg2, Pillow…).
EXTRA_PATHS=""
[ -d /tmp/pyextra ] && EXTRA_PATHS="/tmp/pyextra"
[ -d /tmp/opencode/venv/lib/python3.12/site-packages ] && \
  EXTRA_PATHS="${EXTRA_PATHS:+$EXTRA_PATHS:}/tmp/opencode/venv/lib/python3.12/site-packages"
[ -n "$EXTRA_PATHS" ] && export PYTHONPATH="${EXTRA_PATHS}${PYTHONPATH:+:$PYTHONPATH}"

pick_python() {
  local candidate
  for candidate in \
    "${CNETP_PYTHON:-}" \
    /root/.venvs/cnetp/bin/python \
    /tmp/opencode/venv/bin/python \
    /root/.local/bin/python3.12 \
    ./mon_env/bin/python; do
    [ -n "$candidate" ] || continue
    [ -x "$candidate" ] || continue
    if "$candidate" -c "import django" >/dev/null 2>&1; then
      printf '%s\n' "$candidate"
      return 0
    fi
  done
  return 1
}

PY="$(pick_python)" || {
  echo "ERREUR : aucun interpréteur Python avec Django trouvé." >&2
  echo "Indiquez-en un avec CNETP_PYTHON=/chemin/vers/python." >&2
  exit 2
}
echo "[run_checks] python=$PY"
echo "[run_checks] work=$WORK"

run_py() {
  "$PY" -X pycache_prefix="$WORK/pycache" "$@"
}

retry_run() {
  local attempts="$1"; shift
  local rc=0 i
  for i in $(seq 1 "$attempts"); do
    run_py "$@"
    rc=$?
    [ "$rc" -eq 0 ] && return 0
    # Code 1 = résultat métier (tests en échec, drift de migration) : on ne
    # masque pas par des tentatives. Pour `check`, on retente tout.
    if [ "$MODE" != "check" ] && [ "$rc" -eq 1 ]; then
      return 1
    fi
    echo "[run_checks] tentative $i/$attempts échouée (code $rc) ; nouvel essai…" >&2
    sleep 2
  done
  return "$rc"
}

MODE="${1:-test}"
shift || true

case "$MODE" in
  check)
    retry_run 4 manage.py check
    ;;
  migcheck)
    APP="${1:-${CNETP_MIG_APP:-simulation}}"
    shift || true
    retry_run 3 manage.py makemigrations "$APP" --check --dry-run --verbosity 2
    ;;
  test|pytest)
    retry_run 3 -m pytest "$@" -q --no-migrations --reuse-db -p no:cacheprovider
    ;;
  *)
    echo "Usage : $0 {check|migcheck [app]|test|pytest} [args]" >&2
    exit 2
    ;;
esac
