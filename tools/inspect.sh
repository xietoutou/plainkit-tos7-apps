#!/bin/bash
docker inspect $1 --format "restarts={{.RestartCount}} oom={{.State.OOMKilled}} exit={{.State.ExitCode}} err={{.State.Error}} started={{.State.StartedAt}}"
ls -la ~/tos7test/$1/data/models ~/tos7test/$1/data/ 2>&1 | head -30
