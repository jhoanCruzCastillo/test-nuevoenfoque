#!/usr/bin/env bash
# SOLO DESARROLLO LOCAL (Windows/Mac): Collabora no corre nativo ahí, así que se usa la misma
# imagen y la misma configuración (arrancar-collabora.sh --print-params) dentro de Docker.
# Límites de recursos: COLLABORA_DOCKER_MEMORY / COLLABORA_DOCKER_CPUS (por defecto los de Rise:
# 1g / 2). En desarrollo se pueden subir en .env para trabajar fluido.
#
#   bash collabora/local-docker.sh          arranca (o reinicia) el contenedor
#   bash collabora/local-docker.sh --stop   lo detiene y elimina
#   bash collabora/local-docker.sh --logs   sigue los logs
set -euo pipefail
cd "$(dirname "$0")/.."
export MSYS_NO_PATHCONV=1

NAME=ne-collabora
IMAGE=collabora/code:26.04.6.2.1

if [ -f .env ]; then
  set -a
  # shellcheck disable=SC1091
  . ./.env
  set +a
fi

case "${1:-}" in
  --stop) docker rm -f "$NAME" >/dev/null 2>&1 && echo "detenido"; exit 0 ;;
  --logs) exec docker logs -f "$NAME" ;;
esac

# Dentro del contenedor tiene que escuchar en todas las interfaces.
export COLLABORA_LISTEN=any
EXTRA="$(bash collabora/arrancar-collabora.sh --print-params)"
PORT_C="${COLLABORA_PORT:-9980}"

docker rm -f "$NAME" >/dev/null 2>&1 || true
docker run -d --name "$NAME" \
  --memory="${COLLABORA_DOCKER_MEMORY:-1g}" --cpus="${COLLABORA_DOCKER_CPUS:-2}" \
  -p "127.0.0.1:${PORT_C}:${PORT_C}" \
  --add-host=host.docker.internal:host-gateway \
  -e "extra_params=${EXTRA}" \
  -e DONT_GEN_SSL_CERT=1 \
  "$IMAGE" >/dev/null

echo "Collabora arrancando en http://127.0.0.1:${PORT_C} (contenedor ${NAME})"
echo "límites: ${COLLABORA_DOCKER_MEMORY:-1g} RAM / ${COLLABORA_DOCKER_CPUS:-2} CPU"
echo "extra_params: ${EXTRA}"
