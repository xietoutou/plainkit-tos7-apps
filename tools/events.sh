#!/bin/bash
docker ps --format "{{.Names}} {{.Status}}"
journalctl -u docker --since "-20 min" --no-pager 2>/dev/null | tail -5
docker events --since 20m --until 0s --filter container=plainkit-localai --format "{{.Time}} {{.Action}}" 2>/dev/null | tail -20
