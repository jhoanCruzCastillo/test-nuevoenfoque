#!/usr/bin/env bash
# Configuración ÚNICA de Collabora (coolwsd 26.04.6.2). No se edita el coolwsd.xml de la imagen:
# todo sale de estas variables.
#
#   bash collabora/arrancar-collabora.sh                 -> ejecuta coolwsd nativo en primer plano (Rise)
#   bash collabora/arrancar-collabora.sh --print-params  -> imprime las opciones para la variable
#                                                           `extra_params` de la imagen Docker
#                                                           collabora/code (que no trae bash)
#
# Variables (valores por defecto = Rise):
#   COLLABORA_PORT              9980
#   COLLABORA_LISTEN            loopback | any         (Rise: loopback; Docker/Railway: any)
#   COLLABORA_SSL_TERMINATION   false | true           (true solo si hay HTTPS delante, p. ej. Railway)
#   COLLABORA_WOPI_HOSTS        hosts que pueden hacer de servidor WOPI, separados por coma
#                               (solo host[:puerto], sin esquema). El resto se rechaza.
#   COLLABORA_PRESPAWN          1
#   COLLABORA_MAX_CONCURRENCY   2
#   COLLABORA_LOG_LEVEL         warning
#   COLLABORA_HOME_MODE         true | false           (true: sin bienvenida ni encuestas; tope de
#                                                       20 conexiones / 10 documentos, suficiente
#                                                       con la RAM de Rise)
#   COLLABORA_POST_ALLOW        rangos extra (CIDR, separados por coma) que pueden usar la API REST
#                               (convert-to). Railway: fd00::/8 (red privada IPv6). Rise: vacío.
#   COLLABORA_DISK_SHIM         0 | 1                  (Rise: 1, disco al 95 %)
#   COLLABORA_DISK_SHIM_LIB     ruta a la librería LD_PRELOAD del shim (solo modo nativo)
# Solo modo nativo (Rise):
#   COOLWSD_BIN                 coolwsd
#   COLLABORA_SYSTEMPLATE, COLLABORA_CHILD_ROOTS, COLLABORA_FILE_SERVER_ROOT, COLLABORA_CACHE
#                               rutas de la instalación sin root (si están vacías se usa coolwsd.xml)
set -euo pipefail

PORT_C="${COLLABORA_PORT:-9980}"
LISTEN="${COLLABORA_LISTEN:-loopback}"
SSL_TERM="${COLLABORA_SSL_TERMINATION:-false}"
WOPI_HOSTS="${COLLABORA_WOPI_HOSTS:-127.0.0.1}"
PRESPAWN="${COLLABORA_PRESPAWN:-1}"
CONCURRENCY="${COLLABORA_MAX_CONCURRENCY:-2}"
LOG_LEVEL="${COLLABORA_LOG_LEVEL:-warning}"
HOME_MODE="${COLLABORA_HOME_MODE:-true}"

params=(
  "--port=${PORT_C}"
  "--o:ssl.enable=false"
  "--o:ssl.termination=${SSL_TERM}"
  "--o:net.listen=${LISTEN}"
  "--o:num_prespawn_children=${PRESPAWN}"
  "--o:per_document.max_concurrency=${CONCURRENCY}"
  "--o:security.enable_macros_execution=false"
  "--o:admin_console.enable=false"
  "--o:logging.level=${LOG_LEVEL}"
  "--o:home_mode.enable=${HOME_MODE}"
  "--o:storage.filesystem[@allow]=false"
  "--o:storage.wopi[@allow]=true"
  "--o:storage.wopi.alias_groups[@mode]=groups"
)

# Un grupo por host permitido. Los puntos se escapan: coolwsd interpreta el host como regex.
i=0
IFS=',' read -ra hosts <<<"${WOPI_HOSTS}"
for h in "${hosts[@]}"; do
  h="$(echo "$h" | tr -d '[:space:]')"
  [ -z "$h" ] && continue
  h="${h//./\\.}"
  params+=("--o:storage.wopi.alias_groups.group[${i}].host=${h}")
  params+=("--o:storage.wopi.alias_groups.group[${i}].host[@allow]=true")
  i=$((i + 1))
done
# Rangos extra para POST (convert-to). La imagen trae 5 entradas (0-4): se agregan desde la 5.
j=5
IFS=',' read -ra allows <<<"${COLLABORA_POST_ALLOW:-}"
for a in "${allows[@]}"; do
  a="$(echo "$a" | tr -d '[:space:]')"
  [ -z "$a" ] && continue
  params+=("--o:net.post_allow.host[${j}]=${a}")
  j=$((j + 1))
done

if [ "$i" -eq 0 ]; then
  echo "[collabora] COLLABORA_WOPI_HOSTS vacío: ningún servidor WOPI podría conectarse" >&2
  exit 1
fi

if [ "${1:-}" = "--print-params" ]; then
  printf '%s ' "${params[@]}"
  echo
  exit 0
fi

# ---- modo nativo (Rise) ----
BIN="${COOLWSD_BIN:-coolwsd}"
[ -n "${COLLABORA_SYSTEMPLATE:-}" ] && params+=("--o:sys_template_path=${COLLABORA_SYSTEMPLATE}")
[ -n "${COLLABORA_CHILD_ROOTS:-}" ] && params+=("--o:child_root_path=${COLLABORA_CHILD_ROOTS}")
[ -n "${COLLABORA_FILE_SERVER_ROOT:-}" ] && params+=("--o:file_server_root_path=${COLLABORA_FILE_SERVER_ROOT}")
[ -n "${COLLABORA_CACHE:-}" ] && params+=("--o:cache_files.path=${COLLABORA_CACHE}")

if [ "${COLLABORA_DISK_SHIM:-0}" = "1" ]; then
  lib="${COLLABORA_DISK_SHIM_LIB:-}"
  if [ -n "$lib" ] && [ -f "$lib" ]; then
    export LD_PRELOAD="${lib}${LD_PRELOAD:+:$LD_PRELOAD}"
  else
    echo "[collabora] COLLABORA_DISK_SHIM=1 pero COLLABORA_DISK_SHIM_LIB no existe: '${lib}'" >&2
  fi
fi

echo "[collabora] ${BIN} ${params[*]}"
# exec: coolwsd queda como el proceso en primer plano y recibe SIGTERM directamente.
exec "${BIN}" --disable-cool-user-checking "${params[@]}"
