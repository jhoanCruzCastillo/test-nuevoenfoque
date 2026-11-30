#!/usr/bin/env bash
# Lanzador para Rise (sin Docker, sin root). Cada servicio = un comando en primer plano,
# lanzado aquí en segundo plano con nohup. Arranque automático: crontab
#   @reboot bash /home/dev-jhoan/proyectos/proyectafacil/new-enfoque/arrancar.sh
#
#   bash arrancar.sh            arranca collabora + app (si no están corriendo)
#   bash arrancar.sh --build    npm ci + build de Angular (cabe en 900 MB de RAM)
#   bash arrancar.sh --stop     SIGTERM a los servicios (terminan escrituras y salen)
#   bash arrancar.sh --status   estado de los procesos y /api/health
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"

# nvm (Node 22.23.2) en sesiones no interactivas como cron.
export NVM_DIR="${NVM_DIR:-$HOME/.nvm}"
# shellcheck disable=SC1091
[ -s "$NVM_DIR/nvm.sh" ] && . "$NVM_DIR/nvm.sh" && nvm use 22.23.2 >/dev/null 2>&1 || true

if [ -f .env ]; then
  set -a
  # shellcheck disable=SC1091
  . ./.env
  set +a
fi

RUN=run
LOGS=logs
mkdir -p "$RUN" "$LOGS"

is_up() { [ -f "$RUN/$1.pid" ] && kill -0 "$(cat "$RUN/$1.pid")" 2>/dev/null; }

start() {
  local name=$1; shift
  if is_up "$name"; then
    echo "$name ya está corriendo (pid $(cat "$RUN/$name.pid"))"
    return
  fi
  nohup "$@" >>"$LOGS/$name.log" 2>&1 &
  echo $! >"$RUN/$name.pid"
  echo "$name arrancado (pid $!), log: $LOGS/$name.log"
}

stop() {
  local name=$1
  if is_up "$name"; then
    local pid
    pid=$(cat "$RUN/$name.pid")
    kill -TERM "$pid"
    for _ in $(seq 1 20); do kill -0 "$pid" 2>/dev/null || break; sleep 0.5; done
    kill -0 "$pid" 2>/dev/null && kill -KILL "$pid"
    echo "$name detenido"
  fi
  rm -f "$RUN/$name.pid"
}

case "${1:-}" in
  --build)
    npm ci --omit=dev
    npm ci --prefix frontend
    npm run build --prefix frontend
    ;;
  --stop)
    stop app
    stop collabora
    ;;
  --status)
    for s in collabora app; do
      if is_up "$s"; then echo "$s: corriendo (pid $(cat "$RUN/$s.pid"))"; else echo "$s: detenido"; fi
    done
    curl -s "http://127.0.0.1:${PORT:-5183}/api/health" || echo '{"ok":false}'
    echo
    ;;
  "")
    start collabora bash collabora/arrancar-collabora.sh
    start app node backend/server.mjs
    ;;
  *)
    echo "uso: bash arrancar.sh [--build|--stop|--status]" >&2
    exit 1
    ;;
esac
