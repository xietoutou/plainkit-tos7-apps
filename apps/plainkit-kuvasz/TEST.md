# Kuvasz 4.10.0 for TOS 7: test report

Package: `plainkit-kuvasz` (x86_64 and aarch64: `kuvaszmonitoring/kuvasz:4.10.0`, the official image of the Kuvasz
project on Docker Hub for amd64 and arm64, plus `postgres:18.7-alpine3.25` and `busybox:1.37.0-musl`). All images are
used unmodified (Kuvasz: AGPL-3.0, PostgreSQL: PostgreSQL License, BusyBox: GPL-2.0).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directories are owned by 1000:1000, then the images are pulled, created and started. Kuvasz was opened
from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- Three services, all `user: 1000:1000`, all capabilities dropped, `no-new-privileges`:
  - `plainkit-kuvasz-secrets` (BusyBox, read-only) creates on the first start: the database password and a random
    base for the session signing key in `secrets/` (mode 600), `login/admin-password.txt` (user `admin`, random
    password, readable with File Manager), `config/kuvasz.yml` (only comments, with an e-mail notification
    example) and `config/timezone` (`UTC`). Existing files are never overwritten. Then it idles and exits on TERM.
  - `plainkit-kuvasz-db` (PostgreSQL 18) with its data in `db/`.
  - `plainkit-kuvasz` on port 8080, published as 18158, read-only root file system, `/tmp` as tmpfs (YAML and CSV
    exports), as in upstream's "non-root" recipe. The JVM settings of the image are unchanged.
- Upstream's compose file uses fixed placeholder credentials (`YourSuperSecretUsername` / `YourSuperSecretPassword`)
  that the user must edit. Kuvasz has one administrator that is configured, not stored in the database
  (`ADMIN_USER` / `ADMIN_PASSWORD`). The start script reads both from `login/admin-password.txt`, so the login is
  random from the first start and is changed by editing the file and restarting. It checks Kuvasz's own rules
  first (password at least 12 characters and different from the user name, optional API key at least 16
  characters) and stops with a clear `PlainKit:` message in the log if they are not met.
- Session signing key (`micronaut.security.token.jwt.signatures.secret.generator.secret`): upstream generates a new
  one on every start, so every restart signs everybody out. The package derives it (SHA-256) from the random base
  in `secrets/` plus the user name, password and API key: sessions survive restarts and reinstalls, and changing
  the login in the file signs out all existing sessions.
- `config/timezone`: Kuvasz shows times in the time zone of the server (`TZ`), not of the browser. The start script
  sets `TZ` from the first line of this file when it names a zone in the image's `/usr/share/zoneinfo`, otherwise
  `UTC` with a log message.
- `ENABLE_CHECK_UPDATES=false`: no background requests to GitHub. New versions come with package versions.
- Not available in this package: Docker container monitors (they need the Docker socket).

## Results

| Test | Result |
|---|---|
| Fresh install, both arches' compose valid (`build.py`, `check.sh`) | PASS |
| Healthy after first start (database created, migrations run) | PASS, 10 s |
| All processes run as uid 1000 (`ps` in the app container), `CapEff` 0, `NoNewPrivs` 1 | PASS |
| Log in from the LAN IP with the user name and password from the login file | PASS |
| Wrong password refused, API without login returns 401 | PASS |
| HTTP monitor of a LAN service and of `https://example.com`: UP | PASS |
| HTTP monitor of a closed port: DOWN with "Connection refused", incident recorded | PASS |
| SSL check of `https://expired.badssl.com/`: certificate reported as invalid (expired) | PASS |
| Ping monitors (LAN host and 1.1.1.1) without any capability (unprivileged ICMP sockets) | PASS |
| Notification channel added in `config/kuvasz.yml` (Slack-compatible webhook to a test listener), restart: the DOWN message of a new failing monitor arrives | PASS |
| Public status page opens without login, private status page returns 404 without login | PASS |
| Restart: session stays valid | PASS |
| User name and password changed in the file, plus an API key line, restart: old session 401, old login refused, new login works, API with `X-API-KEY` 200, wrong key 401 | PASS |
| Password shorter than 12 characters, API key shorter than 16: app stops with a clear message, starts again after the file is fixed (also with Windows line endings) | PASS |
| `config/timezone` set to `Asia/Bangkok`: incident times shown in Bangkok time; unknown name: UTC and a log message | PASS |
| Uninstall and reinstall with the data kept: monitors, history, login file, settings and session kept | PASS |
| Update of an existing install to this compose: missing `config/timezone` created, nothing else changed | PASS |
| Memory after the tests (`docker stats`) | app about 370 MB, PostgreSQL about 35 MB, no anonymous volumes |

## Notes for the reviewer

- Log in with the user name and password in `DockerAppData/plainkit-kuvasz/login/admin-password.txt`.
- The first checks of a new monitor run within its interval (60 s minimum in the UI). SSL checks are switched on
  per HTTP monitor and run on their own schedule.
- Status pages marked public are meant to be opened without login, as in upstream.
