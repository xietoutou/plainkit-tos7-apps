#!/bin/bash
# Simulate uninstall (keep data) + reinstall, then print health and files
APP=$1; cd ~/tos7test/$APP || exit 1
docker compose -p $APP down && echo "--- uninstalled (data kept)"
docker compose -p $APP create >/dev/null 2>&1 && docker compose -p $APP start >/dev/null 2>&1
for i in $(seq 1 ${WAIT_LOOPS:-40}); do
  st=$(docker compose -p $APP ps --format '{{.Name}} {{.Health}}'); echo "$st" | grep -qv healthy || { echo "healthy again after $((i*5))s"; break; }; sleep 5; done
docker compose -p $APP ps --format '{{.Name}} {{.Status}}'
