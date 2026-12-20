# Alerta 9.2.0 for TOS 7: test report

Package: `plainkit-alerta` (x86_64 and aarch64). Images, used unmodified and pulled from Docker Hub for amd64 and
arm64: `alerta/alerta-web:9.2.0` (the project's own image: Alerta server 9.2.0, web UI 8.7.2, nginx, uWSGI and
supervisord), `postgres:18.7-alpine3.25` and `alpine:3.25.0` (Alerta: Apache-2.0, docker-alerta: MIT).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the images are pulled, created and started. Alerta was used from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. All alerts, heartbeats,
blackouts and users in the screenshots were made up for this test.

## Packaging notes

- Three containers: `plainkit-alerta-secrets` (alpine, creates the database password once and then idles),
  `plainkit-alerta-db` (PostgreSQL 18, uid 1000) and `plainkit-alerta` (port 18212, the only published port).
- `plainkit-alerta` runs as `1000:1000` with a read-only root file system, all capabilities dropped,
  `no-new-privileges` and `/tmp` on tmpfs. Upstream's entry script renders its configuration files into `/app` and
  `/web` inside the image, which needs a writable image. The start command renders the same files (server config,
  client config, nginx, uWSGI, supervisord) into `/tmp/pk` and nginx answers `/config.json` for the web UI itself.
  The secret values (database password, session signing key) are only in `/tmp/pk/alertad.conf` (mode 600).
- `AUTH_REQUIRED = True` and `SIGNUP_ENABLED = False`: everything needs a sign-in, administrators add users.
- Sign-in:
  - `login/admin-password.txt` (mode 644, Username `admin`, random password) is written when missing. A missing or
    invalid line stops the start with a message.
  - The Username in the file is the administrator (`ADMIN_USERS`).
  - When the file differs from the last applied one (sha256 in `data/.plainkit/applied`), the account gets the
    password from the file before the API starts (Alerta's own `User.update`, bcrypt), or is created as an
    administrator when the name is new. The password is never passed on the command line or kept anywhere but the
    login file.
- The housekeeping job (deletes old closed, expired and informational alerts) and the heartbeat job run under
  supervisord as upstream and call the API with an API key. At every start the previous key of the package is
  deleted and a new one is created (scopes `read`, `write:alerts`, `admin:management`), kept only in `/tmp/pk`.
  Upstream creates a new key at the first start of each container and never deletes the old ones.
- Quieter logs than upstream: no nginx access log and no uWSGI request log (as upstream without DEBUG), the jobs'
  table output is dropped (errors still logged), uWSGI workers are recycled every hour instead of every 30 seconds.
  uWSGI runs 2 worker processes instead of 5.
- Health check: the login file has been applied and `/api/management/healthcheck` answers through nginx.

## Results (x86_64)

| Test | Result |
|---|---|
| Fresh install: healthy after 10 s, uid 1000, CapEff 0, NoNewPrivs 1, only bind mounts | PASS |
| `login/admin-password.txt` created (mode 644). Sign-in with it works through the API and the web UI, role admin | PASS |
| A wrong password is rejected (401), sign-up is refused (403 "user signup is disabled", the button is greyed out) | PASS |
| Anonymous calls to `/api/alerts` and `/api/users` are refused (401) | PASS |
| Alerts sent with the API (6 alerts in Production and Development), alert list, detail and history shown | PASS |
| Heartbeats sent and listed, blackouts created and listed | PASS |
| User added by the administrator (Mia Chen, role user): can read and send alerts, `/api/users` refused (403), sees no API keys | PASS |
| User edit dialog has Password and Confirm Password fields (administrators set passwords there) | PASS |
| Housekeeping and heartbeat jobs run every minute without errors, their key is used (count rises) | PASS |
| Restart: stop 2 s, healthy after 3 s, still exactly one package API key, data kept | PASS |
| Password line changed, restart: healthy after 4 s, the new password works, the old one is rejected | PASS |
| New Username line (ops.lead): created as a second administrator, both keep their role | PASS |
| Invalid login file (password too short): the start stops with the message. With the file fixed it is healthy again after 16 s | PASS |
| No password from the login file or of the added user in the container logs, `data/` or `secrets/` | PASS |
| `docker kill` then start: healthy after 3 s. Compose down and up with data kept: healthy after 3 s, alerts and users there | PASS |
| Files in `data/` and `secrets/` 600 / 700, login file 644 | PASS |
| Memory about 95 MB (Alerta) + 36 MB (PostgreSQL), image 1.3 GB (435 MB download), database 64 MB | INFO |

## aarch64 results

The arm64 images (`docker image inspect` reports arm64 for all three) were installed the same way under QEMU
user-mode emulation (binfmt). `uname -m` is aarch64 in the container, it runs as uid 1000, CapEff 0, NoNewPrivs 1.

| Check | Result |
|---|---|
| First start | healthy after about 30 s under emulation, no restart |
| Sign-in, wrong password, sign-up, anonymous calls, alerts, adding a user, user refused on `/api/users`, web UI sign-in | same results as on x86 |
| New Password line in the login file, restart | stop 4 s, healthy after 22 s, new password works, old one refused, the other user kept |
| Invalid login file, then fixed | stops with the message, healthy again after 27 s |
| Compose down and up | healthy after 21 s, alerts kept |
| Password in logs | not found |
| Memory (under emulation) | about 250 MB (Alerta) + 58 MB (PostgreSQL) |

Under emulation nginx logs `io_setup() failed (38: Function not implemented)` once at start: QEMU user mode has no
Linux AIO. nginx keeps running and serves normally, the message does not appear on x86.

## Outside services

Watching the containers' TCP connections for 80 seconds while the jobs ran and the web UI was used showed only
connections inside the container and to the database container. The web UI loads nothing from other hosts (checked
with the browser on Alerts, Heartbeats, Users, Groups, Blackouts, Permissions, API Keys, Reports, Profile, Settings
and About). The notification plugins in the image (Slack, Telegram, Microsoft Teams, PagerDuty, e-mail and others)
are not enabled by this package.

## Known limits

- No notifications: Alerta itself only collects and shows alerts. The plugins that forward alerts need settings in
  the server configuration file, which this package writes at every start and does not expose.
- Alerts must use the environment Production or Development (upstream default `ALLOWED_ENVIRONMENTS`). Others are
  rejected by the `reject` plugin.
- Profile has no password field. Administrators set passwords under Users. "Forgot password" needs e-mail, which is
  not set up, so the login file is the way back in for administrators.
- The login file keeps the last password written to it. After a change in Alerta it is out of date until edited.
