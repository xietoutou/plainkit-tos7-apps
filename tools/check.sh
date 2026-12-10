#!/bin/bash
# Run the official TOSAppSelfTestingTool (-c) on dist packages; optional args = app ids
cd /mnt/c/Users/xieto/Desktop/claude/tos7
T=$HOME/.local/bin/tst
[ -x "$T" ] || { mkdir -p $HOME/.local/bin; cp tools/TOSAppSelfTestingTool_amd64 "$T"; chmod +x "$T"; }
if [ $# -gt 0 ]; then files=$(for a in "$@"; do ls dist/${a}_*.tar.gz; done); else files=$(ls dist/*.tar.gz); fi
for f in $files; do echo "=== $f"; "$T" -c "$f"; echo "exit=$?"; done
