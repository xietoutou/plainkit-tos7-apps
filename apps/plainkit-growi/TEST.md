# GROWI 8.0.14 for TOS 7: test report

Package: `plainkit-growi` (x86_64 and aarch64). Images, used unmodified and pulled from Docker Hub for amd64 and
arm64:

- `growilabs/growi:8.0.14`: GROWI 8.0.14 (https://github.com/growilabs/growi, MIT), the image published by the
  project. It is a Node.js hardened image with no shell and no `wget`, user `node`.
- `mongo:8.0.40-noble`: the database. It also runs the small admin setup step, because it has `mongosh`.
- `busybox:1.37.0-musl`: makes the secrets on the first start. It also gives the app container a static `busybox`
  for its health check.

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the images are pulled, created and started. The app was used from
another machine through the host's LAN IP, the way users open it on a NAS. All pages, users and files are made-up
test data (`tools/growi_test.py seed`).

## Packaging notes

- Four containers, all running as `1000:1000`. All capabilities are dropped and `no-new-privileges` is set, except
  on the database, which is the official image unchanged. The secrets and init containers have a read-only root
  file system.
  - `plainkit-growi-secrets` (busybox):
    - On the first start it writes three secrets to `secrets/`, each mode 600: a random MongoDB password, a
      replica-set key file and a password seed. It also writes `login/admin-password.txt` (644) when it is missing:
      `Username: admin` and `Password: Gw-` followed by 24 random hex characters.
    - On every start it writes `secrets/growi.env` (600) with `MONGO_URI`, `PASSWORD_SEED` and the
      `AUTO_INSTALL_ADMIN_*` values, and copies `/bin/busybox` to `tools/busybox` (755). Then it idles.
  - `plainkit-growi-db` (MongoDB 8.0):
    - It runs with `--replSet rs0 --keyFile`, because GROWI needs a replica set for change streams and
      transactions.
    - The root user `growi` is made from `MONGO_INITDB_ROOT_PASSWORD_FILE`.
    - The health check initiates the one-member set on the first start.
  - `plainkit-growi-init` (mongo image, `mongosh`), before the app starts:
    - It sets `security:registrationMode` to `Closed` only if it is not set yet (`$setOnInsert`), so an admin can
      open sign-up later.
    - When the Password line of the login file has changed since the last start, it sets that password on the
      `admin` account and deletes the account's sessions. Changes are found by keeping the hash of the file password
      in a `plainkit_state` collection.
    - After that it reports healthy. The app's own installer creates the account on the first start and then
      leaves it "waiting for approval", because sign-up is closed. The init step activates it once (`status` 2) and
      logs `PlainKit: admin account ready`.
  - `plainkit-growi` (the app):
    - The entrypoint is the image's own one: `node --env-file=/secrets/growi.env /docker-entrypoint.ts`. This keeps
      the database password and admin password out of the container environment and out of `docker inspect`.
    - Environment: `FILE_UPLOAD=local` (attachments in `data/uploads`), `OPENTELEMETRY_ENABLED=false` (upstream
      sends telemetry by default), `AUTO_INSTALL_GLOBAL_LANG=en_US`, `DEFAULT_EMAIL_PUBLISHED=false`,
      `LOCAL_STRATEGY_PASSWORD_RESET_ENABLED=false` (no e-mail is set up).
    - Port 18200 is published to container port 3000.
    - The root file system is not read-only: the image's entrypoint creates the `public/uploads` link at start.
- Admin password from the file. GROWI stores `sha256(PASSWORD_SEED + password)`.
  - If the user changes the password inside GROWI, that password stays: the file hash is unchanged, so nothing is
    done.
  - If the user edits the Password line and restarts, the file wins.
  - If the user deletes the file and restarts, a new random password is written and set.
- Health checks:
  - App: the image has no shell or `wget`, so the check runs `/tools/busybox wget` against
    `http://127.0.0.1:3000/_api/v3/healthcheck`.
  - Database: `mongosh` with `rs.status()`.
  - Secrets: the files exist.
  - Init: the pre-start step finished.
- Not included:
  - Elasticsearch / OpenSearch, so full-text search is off. It needs plugins downloaded at start and about 1 GB of
    memory.
  - The PDF converter service for bulk PDF export, and the separate Slack bot proxy. The description says so.

## x86_64 results

| Check | Result |
|---|---|
| First install | all four containers healthy after 10–15 s, `admin account ready` in the init log |
| Data folders | `secrets/` files 600, `login/admin-password.txt` 644, `tools/busybox` 755, all owned by 1000 |
| Anonymous API | `/_api/v3/personal-setting`, `/_api/v3/users`, `/_api/v3/app-settings`, `/_api/v3/page-listing/root`, `/_api/v3/page?path=/`, creating a page: 403 |
| Sign-up | 403 `message.registration_closed` |
| Wrong password, unknown user, forged `connect.sid` cookie | sign-in refused, forged cookie 403 |
| Right password | signed in, `admin: true`, cookie `connect.sid` HttpOnly and host-only (domain = the IP used) |
| Logout, call after logout | OK, 403 |
| Seed | 4 pages created (201), a user invited by the admin (201), page tree lists them |
| Web UI (Chromium from another machine) | sign-in page, home, pages, editor, admin security settings all load, no console errors |
| WebSockets | `/socket.io/` and `/yjs/<page id>` (live co-editing) connected |
| Requests to other sites | only `embed.diagrams.net/js/viewer-static.min.js` (draw.io viewer). The privacy note says so. |
| Attachments | upload 200, download matches the file, stored in `data/uploads/attachment/` (644). Anonymous request redirected to `/login`. |
| Restart of the whole app | healthy again after 7 s, data kept |
| Password set from the file (Password line edited, restart) | init log `the admin password was set`, old password refused, new password signs in |
| Password changed inside GROWI, then restart | the new password still works, the file password is refused (the file is not reapplied) |
| Stop | about 2 s |
| Remove and install again (`down` / `up`, data folders kept) | healthy, pages, users and attachments still there |
| Memory | app 215 MB, database 276 MB, secrets and init under 2 MB |
| Process user and capabilities | uid 1000 in all four containers, `CapEff` 0 in all of them (read from `/proc/<pid>/status` on the host) |
| Secrets in logs | neither the database password nor the admin password appears in any log |
| Errors in the app log | `Failed to initialize search delegator` (no Elasticsearch, expected). On page saves: `Global notification failed: Invalid URL`, until the Site URL is set in App Settings. The description says to set it. |
| Outgoing connections of the app | none open |

The page "change password" API returns the user record, including the password hash, to the signed-in user. This is
upstream behaviour and was not changed.

## aarch64 results (QEMU user emulation on the same host)

| Check | Result |
|---|---|
| Images | all three pulled as `arm64`, `uname -m` aarch64 |
| First install | all healthy after 338 s under emulation (the app builds its caches and runs the migrations on the first start), admin account ready |
| API checks (same as above) | same results |
| Seed and count | all created, all listed |
| Restart | healthy again after 127 s under emulation, data kept |
| Password set from the file | init log `the admin password was set`, new password signs in |
| Memory | app 583 MB, database 450 MB (both higher under emulation) |
| Stop | 2.1 s |

The web interface is the same JavaScript on both architectures and was tested on x86_64 only.

## Not tested

- E-mail (off in this package), LDAP, SAML, OpenID Connect, Google and GitHub sign-in, S3 / Azure / GCS file storage,
  Slack, the AI assistant, plugins and the PDF bulk export. They need outside services or extra containers, and they
  stay off unless the user sets them up.
