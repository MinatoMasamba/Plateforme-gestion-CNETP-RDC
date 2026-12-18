#!/usr/bin/env bash
# Lance le serveur CNE-ITP sur le port 8001, accessible aux autres PC du meme WiFi.
set -u

PROJET="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PORT=8001
PY="$PROJET/mon_env/bin/daphne"

titre() {
  printf '\n\033[1;36m==============================================\033[0m\n'
  printf '\033[1;36m        CNE-ITP  -  SERVEUR LOCAL\033[0m\n'
  printf '\033[1;36m==============================================\033[0m\n\n'
}

# Adresse IPv4 du reseau local (premiere adresse non-loopback).
detecte_ip() {
  local ip=""
  ip="$(hostname -I 2>/dev/null | awk '{for(i=1;i<=NF;i++) if($i ~ /^[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+$/ && $i !~ /^127\./){print $i; exit}}')"
  [ -z "$ip" ] && ip="$(ip -4 route get 1.1.1.1 2>/dev/null | awk '{for(i=1;i<=NF;i++) if($i=="src"){print $(i+1); exit}}')"
  [ -z "$ip" ] && ip="$(nmcli -g IP4.ADDRESS device show wlo1 2>/dev/null | cut -d/ -f1 | grep -oE '^[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+$' | grep -v '^127\.' | head -1)"
  [ "$ip" = "127.0.0.1" ] && ip=""
  printf '%s' "$ip"
}

# Le reseau peut mettre quelques secondes a etre pret apres le demarrage.
IP=""
for _ in $(seq 1 15); do
  IP="$(detecte_ip)"
  [ -n "$IP" ] && break
  sleep 1
done
AIRE_IP=""
[ -z "$IP" ] && { AIRE_IP="1"; IP="127.0.0.1"; }

titre

if [ ! -x "$PY" ]; then
  printf '\033[1;31mERREUR : daphne introuvable.\033[0m\n'
  printf 'Verifiez que le venv existe : %s\n' "$PROJET/mon_env"
  printf '\nAppuyez sur Entree pour fermer...'
  read -r _
  exit 1
fi

ouvre_navigateur() {
  ( for _ in $(seq 1 90); do
      if ss -ltn 2>/dev/null | grep -qE ":$PORT( |$)"; then
        xdg-open "http://127.0.0.1:$PORT" >/dev/null 2>&1
        exit 0
      fi
      sleep 1
    done ) &
}

# Port deja utilise ?
if ss -ltn 2>/dev/null | grep -qE ":$PORT( |$)"; then
  PID="$(ss -ltnp 2>/dev/null | grep -E ":$PORT( |$)" | grep -oE 'pid=[0-9]+' | head -1 | cut -d= -f2)"
  CMD=""
  [ -n "$PID" ] && CMD="$(tr '\0' ' ' < "/proc/$PID/cmdline" 2>/dev/null)"

  if [ -n "$PID" ] && printf '%s' "$CMD" | grep -qE "manage\.py runserver|daphne"; then
    printf '\033[1;33mUn ancien serveur du projet occupe le port %s, redemarrage...\033[0m\n\n' "$PORT"
    kill "$PID" 2>/dev/null
    for _ in $(seq 1 10); do
      ss -ltn 2>/dev/null | grep -qE ":$PORT( |$)" || break
      sleep 1
    done
  else
    printf '\033[1;31mLe port %s est deja utilise par un autre programme.\033[0m\n' "$PORT"
    printf 'Fermez-le puis relancez ce raccourci.\n\n'
    printf 'Appuyez sur Entree pour fermer...'
    read -r _
    exit 1
  fi
fi

printf '  Depuis ce PC          : \033[1;32mhttp://127.0.0.1:%s\033[0m\n' "$PORT"
if [ -n "$AIRE_IP" ]; then
  printf '  Depuis les autres PC  : \033[1;31mAdresse WiFi introuvable (connectez ce PC au WiFi puis relancez)\033[0m\n'
else
  printf '  Depuis les autres PC  : \033[1;32mhttp://%s:%s\033[0m\n' "$IP" "$PORT"
  printf '  (meme reseau WiFi)\n'
fi
printf '\n'
# Verifie que le pare-feu laisse passer le port (ufw actif par defaut sur Ubuntu).
if command -v ufw >/dev/null 2>&1 || [ -x /usr/sbin/ufw ]; then
  if sudo -n /usr/sbin/ufw status 2>/dev/null | grep -q '^État : actif\|^Status: active'; then
    if ! sudo -n /usr/sbin/ufw status 2>/dev/null | grep -qE ":$PORT(/tcp)? +ALLOW"; then
      printf '  \033[1;33mPare-feu : port %s non autorise.\033[0m\n' "$PORT"
      printf '  Autorisez-le une fois avec : \033[1;36msudo ufw allow %s/tcp\033[0m\n\n' "$PORT"
    fi
  fi
fi
printf '  Port                  : %s\n' "$PORT"
printf '  Dossier               : %s\n\n' "$PROJET"
printf '\033[1;33mPour arreter le serveur : Ctrl+C\033[0m\n'
printf 'Le navigateur s ouvrira des que le serveur est pret (environ 10 s).\n'
printf '%s\n\n' '----------------------------------------------'

# Ouvre le navigateur local une fois le serveur demarre.
ouvre_navigateur

cd "$PROJET" || exit 1
"$PY" -b 0.0.0.0 -p "$PORT" config.asgi:application
CODE=$?

printf '\n\033[1;36mServeur arrete (code %s).\033[0m\n' "$CODE"
printf 'Appuyez sur Entree pour fermer...'
read -r _
exit "$CODE"
