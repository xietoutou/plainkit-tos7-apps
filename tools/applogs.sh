#!/bin/bash
cd ~/tos7test/$1 && docker compose -p $1 ps -a --format "{{.Name}} {{.Status}}" && docker compose -p $1 logs --tail ${2:-40} --no-color
