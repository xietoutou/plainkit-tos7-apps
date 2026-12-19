# Thunderdome 5.49.1 for TOS 7: test report

Package: `plainkit-thunderdome` (x86_64 and aarch64). Images, used unmodified and pulled from Docker Hub for amd64
and arm64:

- `stevenweathers/thunderdome-planning-poker:v5.49.1`: Thunderdome 5.49.1
  (https://github.com/StevenWeathers/thunderdome-planning-poker, Apache-2.0), the image published by the author: one
  static Go program with the built web interface in a `scratch` image (no shell, no other programs), user `appuser`.
- `postgres:17.12-alpine3.25`: the database, and the admin setup step (it has `psql`).
- `busybox:1.37.0-musl`: makes the secrets on the first start, and gives the app container a static `busybox` for
  its health check.

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the images are pulled, created and started. The app was used from
another machine through the host's LAN IP, the way users open it on a NAS. All games, retros, teams and users are
made-up test data (`tools/thunderdome_test.py seed`).

## Packaging notes

- Four containers, all `1000:1000`, read-only root file system (not the database), all capabilities dropped and
  `no-new-privileges` (not the database, which is the official image unchanged):
  - `plainkit-thunderdome-secrets` (busybox): on the first start writes a random database password, cookie hash key
    and AES key (64 hex characters each, mode 600) to `secrets/`, and on every start writes
    `secrets/config.yaml` from them (600) and copies `/bin/busybox` to `tools/busybox` (755). Then it idles.
  - `plainkit-thunderdome-db` (PostgreSQL 17, `POSTGRES_PASSWORD_FILE`).
  - `plainkit-thunderdome` (the app). `secrets/` is mounted read-only at `/etc/thunderdome`, the first folder the app
    reads `config.yaml` from, so the secrets never appear in the environment or in `docker inspect`. The rest is set
    by environment: `DB_HOST`, `COOKIE_SECURE=false`, `HTTP_SECURE_PROTOCOL=false` (plain HTTP on the LAN),
    `SMTP_ENABLED=false`, `CONFIG_AVATAR_SERVICE=goadorable` (avatars made by the app, the upstream default Gravatar
    loads pictures from gravatar.com), `CONFIG_ALLOW_REGISTRATION=false`, `CONFIG_ALLOW_GUESTS=false`. Port 18199 is
    published to container port 8080.
  - `plainkit-thunderdome-init` (postgres image, `psql`): after the app is healthy (it runs the migrations), when
    `login/admin-password.txt` is missing it creates or resets the admin account and writes the file, then idles.
- `http.domain` is set to an empty string in `config.yaml`. Upstream uses it as the Domain attribute of the session
  cookies and in the WebSocket origin check. With a fixed name the browser refuses the cookies when the app is opened
  by the NAS IP; empty, the cookies belong to whatever address is used (checked in the test, the cookie domain was the
  IP the browser used) and the origin check still accepts pages from the same host (`checkOrigin` compares the Origin
  with the request's Host). The only side effect: the content security policy of the pages lists `*.` and `ws://`,
  which Chrome reports as invalid sources in the console and ignores (the policy gets stricter, not looser). The
  WebSockets of games, retros and storyboards connected in every test.
- Sign-in. Upstream has no way to create the first admin except "register, then set `ADMIN_EMAIL` and restart", and
  open sign-up would let anyone on the network register. Sign-up and guests are off; the init step uses the app's own
  database function `thunderdome.user_register(name, email, hash, type)` with a bcrypt hash from `pgcrypto`
  (`crypt(pw, gen_salt('bf', 10))`, `$2a$`, which Go's bcrypt accepts) to create `admin@thunderdome.lan` with type
  `ADMIN`, marks it verified, and writes `login/admin-password.txt` (644: `Email`, `Password: Td-` and 24 random hex
  characters). The password is passed to `psql` as a variable over stdin, not on a command line.
- Lost admin password: delete `admin-password.txt` and restart the app. The init step finds the account and sets a
  new password, turns off its two-factor sign-in (`auth_credential.mfa_enabled`, `user_mfa` rows) and deletes its
  sessions, in one transaction, then writes the new file. Accounts are added by the admin under Admin > Users.
- Health checks: the app image has no shell or `wget`, so its check runs `/tools/busybox wget` (static musl busybox
  from the busybox image) against `http://127.0.0.1:8080/`. Secrets: files exist. Database: `pg_isready`. Init:
  the login file exists.
- E-mail is off (`SMTP_ENABLED=false`), so the app never tries to reach a mail server; password reset and e-mail
  invites are therefore not available, which the description says.

## x86_64 results

| Check | Result |
|---|---|
| First install | all four containers healthy after 10 s, `Admin account ready` in the init log |
| Data folders | `secrets/` files 600, `login/admin-password.txt` 644, `tools/busybox` 755, all owned by 1000 |
| Anonymous API | `/api/auth/user`, `/api/admin/users`, `/api/admin/stats`, a game: 401 `INVALID_USER` |
| Sign-up / guest account | 400 `USER_REGISTRATION_DISABLED` / 400 `GUESTS_USERS_DISABLED` |
| Wrong password, unknown email, forged `sessionId` cookie | 401 |
| Right password | 200, rank `ADMIN`, cookie `sessionId` HttpOnly, SameSite=Strict, host-only (domain = the IP used) |
| Admin API, logout, call after logout | 200, 200, 401 |
| Seed | second user created by the admin, team, poker game with 3 stories, retro, storyboard: all 200 |
| Web UI (Chromium from another machine) | sign-in page, dashboard, game, retro, storyboard, team, admin all load |
| WebSockets | `/api/arena/<game>`, `/api/retro/<retro>`, `/api/storyboard/<board>` connected |
| Requests to other sites | only Google Fonts: `fonts.googleapis.com` (Rajdhani CSS) and `fonts.gstatic.com` (the font); written in the privacy note and the description |
| Restart of the whole app | healthy again after 13 s, data kept |
| Password reset (delete the login file, restart the init container) | new file written, old password 401, new password 200, account still `ADMIN` |
| Stop | about 1 s (the app exits on SIGTERM with 143) |
| Remove and install again (`down` / `up`, data folders kept) | healthy, game, retro, storyboard and team still there |
| Memory | app 26 MB, database 41 MB, secrets and init under 2 MB |
| Process user and capabilities | uid 1000 and `CapEff` 0 in all four containers (read from `/proc/<pid>/status` on the host) |
| Secrets in logs | none of the three secrets and not the admin password appear in any log |
| Warnings and errors in the app log | none (the database logs one `goose_db_version does not exist` on the very first start, the migration tool checking for its table) |
| Outgoing connections of the app | none open |

## aarch64 results (QEMU user emulation on the same host)

| Check | Result |
|---|---|
| Images | all three pulled as `arm64`, `uname -m` aarch64 |
| First install | all healthy after 49 s, admin account ready |
| API checks (same as above) | same results |
| Seed and count | all created, all listed |
| Restart | healthy again after 12 s, data kept |
| Password reset | new password works |
| Web UI | all pages load, the three WebSockets connect, only Google Fonts outside |
| Stop | 1.8 s |

## Not tested

- E-mail (off in this package), LDAP, OpenID Connect, Google sign-in, Jira, GitHub, GitLab and Linear imports, S3
  file storage and the MCP endpoint: they need outside services and are off unless the user sets them up.
