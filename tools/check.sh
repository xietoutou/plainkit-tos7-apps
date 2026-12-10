#!/bin/bash
cd /mnt/c/Users/xieto/Desktop/claude/tos7
for f in dist/*.tar.gz; do echo "=== $f"; /tmp/tst -c "$f"; echo "exit=$?"; done
