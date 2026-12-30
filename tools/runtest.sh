#!/bin/bash
# Usage: runtest.sh <app_id> ; simulates TOS install: data root owned by 1000, pull, create, start, wait healthy
set -u
APP=$1
SRC=/mnt/c/Users/xieto/Desktop/claude/tos7/apps/$APP
W=$HOME/tos7test/$APP
rm -rf "$W"; mkdir -p "$W/data"
sed "s#/Volume1/DockerAppData/$APP#$W/data#g" "$SRC/docker-compose.yml" > "$W/docker-compose.yml"
# Like the App Center installer: only the first-level folders under the app's data root exist before the start
# (a deeper bind source is created by Docker as root:root when its container starts, see the Bar Assistant review).
grep -o "$W/data/[^/:\"]*" "$W/docker-compose.yml" | sort -u | while read d; do mkdir -p "$d"; done
chown -R 1000:1000 "$W/data"
cd "$W"
docker compose -p "$APP" pull -q && docker compose -p "$APP" create && docker compose -p "$APP" start || exit 1
for i in $(seq 1 ${WAIT_LOOPS:-40}); do
  st=$(docker compose -p "$APP" ps --format '{{.Name}} {{.Health}}')
  echo "$st" | grep -qv healthy || { echo "ALL HEALTHY after $((i*5))s"; echo "$st"; break; }
  sleep 5
done
docker compose -p "$APP" ps --format '{{.Name}} {{.Status}}'
docker compose -p "$APP" exec -T "$APP" id 2>/dev/null
docker compose -p "$APP" logs --tail 15
