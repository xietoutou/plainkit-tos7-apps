# Tududi 2.1.7 for TOS 7: test report

Package: `plainkit-tududi` (x86_64 and aarch64). Images, all multi-arch on Docker Hub:

- `chrisvel/tududi:2.1.7` (official tududi image), the web app
- `postgres:16.16-alpine3.25` (official PostgreSQL image), its database; tududi 2.x requires PostgreSQL
- `alpine:3.25.0` (official), a small helper that creates the random secrets on first start

Environment: Ubuntu 22.04, Docker 24.0.7 / Compose v2, install simulated the way the App Center does it
(data directory owned by 1000:1000, then pull, create, start). The web UI was opened from another machine
through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Why three services

tududi needs a PostgreSQL database, a database password, a session secret and a first admin account, and a
TOS app cannot ask the user for values at install time. Instead of hard-coding any secret, the helper service
`plainkit-tududi-secrets` writes random values on first start (and never overwrites them):

- `secrets/db_password` and `secrets/session_secret` (mode 600), read by PostgreSQL
  (`POSTGRES_PASSWORD_FILE`) and by tududi through its entrypoint
- `login/admin-password.txt` (mode 644), the first admin password, which the user opens with the File Manager

tududi's own start script creates the admin `admin@tududi.local` with that password. On later starts the
existing account is left unchanged (upstream `user-create.js` only replaces a password with
`--update-password`), so a password the user changes in the UI is kept. Both other services wait for the
helper (`service_healthy`), and tududi waits for PostgreSQL. All three run as 1000:1000.

## Results

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` (both architectures) | check passed |
| Container users | all three uid=1000 gid=1000 (no root, no privileged mode, no host network); only tududi publishes a port |
| Start-up | all three healthy after about 35 s (tududi healthcheck `GET /api/health`, database `pg_isready`, helper checks the files exist) |
| First sign-in | login page at `http://<NAS-IP>:13002` (screenshot 01); signed in with `admin@tududi.local` and the password from `login/admin-password.txt` |
| Use | added three tasks in the Inbox (screenshot 02) and created the project "NAS upkeep" (screenshot 03) |
| Change password | Profile > Security: changed the generated password, "Password changed successfully" |
| Uninstall / reinstall (data kept) | healthy again after 35 s; log says "User exists, password left unchanged"; the old generated password is refused, the new one works; tasks and project kept |

Notes for users and reviewers

- The admin email and where to find the first password are in the description (`important`) in every language.
- Data: `DockerAppData/plainkit-tududi/` with `db` (PostgreSQL), `uploads`, `backups`, `secrets`, `login`.
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues
