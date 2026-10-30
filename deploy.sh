#!/usr/bin/env bash
# Despliega el recolector en el NAS: sube el código, construye la imagen y reinicia.
# rsync contra el NAS no funciona (lo bloquea su rsync), por eso va con tar | ssh.
set -euo pipefail
cd "$(dirname "$0")"

NAS=nas
BUILD=/volume1/docker/build/churnalismo
COMPOSE=/volume1/docker/compose/churnalismo
DATA=/volume1/docker/appdata/churnalismo

echo "▸ tests en local"
uv run pytest -q

echo "▸ subiendo código"
ssh "$NAS" "rm -rf $BUILD.tmp && mkdir -p $BUILD.tmp $COMPOSE $DATA/pg $DATA/datos"
COPYFILE_DISABLE=1 tar --no-mac-metadata --no-xattrs -czf - --exclude .venv --exclude data --exclude .git --exclude __pycache__ . \
  | ssh "$NAS" "tar xzf - -C $BUILD.tmp && rm -rf $BUILD && mv $BUILD.tmp $BUILD"
ssh "$NAS" "cp $BUILD/deploy/docker-compose.yml $COMPOSE/docker-compose.yml"
# La contraseña de la base se genera una vez y vive solo en el NAS.
ssh "$NAS" "[ -f $COMPOSE/.env ] || (echo POSTGRES_PASSWORD=\$(head -c 24 /dev/urandom | base64 | tr -dc A-Za-z0-9) > $COMPOSE/.env && chmod 600 $COMPOSE/.env)"

echo "▸ construyendo imagen"
ssh "$NAS" "cd $BUILD && docker build -q -t churnalismo:latest . && cd $COMPOSE && docker compose up -d"

echo "▸ comprobando"
for i in $(seq 1 30); do
  if ssh "$NAS" "docker logs churnalismo 2>&1 | grep -q 'descubiertas'"; then
    ssh "$NAS" "docker logs --tail 5 churnalismo"
    # Que haya registrado fuentes no basta: el 2026-10-30 se caía y Docker lo reiniciaba cada 20 s.
    sleep 60
    reinicios=$(ssh "$NAS" "docker inspect -f '{{.RestartCount}}' churnalismo")
    if [ "$reinicios" != 0 ]; then
      echo "✗ el recolector se ha reiniciado $reinicios veces" >&2
      exit 1
    fi
    echo "✓ recolector en marcha"
    exit 0
  fi
  sleep 5
done
echo "✗ no ha registrado ninguna fuente; logs:" >&2
ssh "$NAS" "docker logs --tail 40 churnalismo" >&2
exit 1
