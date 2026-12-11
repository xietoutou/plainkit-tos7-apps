#!/bin/bash
# Usage: cleanup_test.sh <app_id> ; removes the test install, its data, and the app's images that no container uses
cd ~/tos7test/$1 && docker compose -p $1 down -v >/dev/null 2>&1; docker run --rm -v $HOME/tos7test:/x alpine:3.20 rm -rf /x/$1; echo cleaned $1
SRC=/mnt/c/Users/xieto/Desktop/claude/tos7/apps/$1/docker-compose.yml
if [ -f "$SRC" ]; then
  used=$(docker ps -a --format '{{.Image}}' | sort -u)
  for img in $(grep -ho "image: [^ ]*" "$SRC" | awk '{print $2}' | sort -u); do
    echo "$used" | grep -qx "$img" && continue
    docker image rm "$img" >/dev/null 2>&1 && echo "removed image $img"
  done
fi
