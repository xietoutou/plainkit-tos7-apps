# ChurchCRM 7.9.0 for TOS 7: test report

Package: `plainkit-churchcrm` (x86_64 and aarch64). Images, used unmodified and pulled from Docker Hub for amd64
and arm64:

- `churchcrm/crm:7.9.0-php8-apache`: ChurchCRM 7.9.0 (https://github.com/ChurchCRM/CRM, MIT), the image the
  project publishes. It contains PHP 8 with Apache on port 8080, user `www-data`.
- `mariadb:11.8.10-noble`: the database.
- `busybox:1.37.0-musl`: makes the secrets and the login file on the first start.

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the images are pulled, created and started. The app was used from
another machine through the host's LAN IP, the way users open it on a NAS. All families, people, groups and events
are made-up test data (`tools/churchcrm_test.py seed`). The demo data that ChurchCRM can load was not used, because
it contains photos of real people.

## Packaging notes

- Four containers, all running as `1000:1000`. All capabilities are dropped and `no-new-privileges` is set, except
  on the database, which is the official image unchanged. The app, the init step and the secrets step have a
  read-only root file system.
  - `plainkit-churchcrm-secrets` (busybox): on the first start it writes two random database passwords to
    `secrets/` (mode 600). When `login/admin-password.txt` is missing it writes it (644): `Username: Admin` and
    `Password: Cc-` followed by 24 random hex characters. Then it idles.
  - `plainkit-churchcrm-db` (MariaDB 11.8, `MARIADB_*_FILE`). The health check allows 120 s plus 30 retries for
    the first start of a slow NAS.
  - `plainkit-churchcrm-init` (the app image). Upstream writes into its program folder while running:
    `Include/Config.php`, `Include/SystemID.php`, `Include/cache/`, photos and the church logo in `Images/`, and
    logs in `logs/`. These folders are volumes here, owned by 1000:
    - When the program files in the image differ from the last copy (first start, new image), it copies
      `Include/` and `Images/` from the image into the volumes, and the `.htaccess` files of `logs/` and
      `plugins/community/`. Files the app made (Config.php, SystemID.php, cache, photos) are kept. On an ordinary
      restart nothing is copied, so the running app never sees half-copied files.
    - On every start it writes `Include/Config.php` (600) from the database password. The app address
      (`$URL[0]`, used for the member portal logo, PDF logos, calendar links and e-mails) is built from the
      request's Host header, after checking that it is a plain host name or IP with an optional port. If it is
      not, `http://localhost:18201/` is used. So the app works under any IP or name of the NAS. Upstream wants a
      fixed address there.
    - After the app is up: when the Password line of the login file changed since the last start, it sets that
      password on the Admin account. It stores a bcrypt hash (`password_hash`, as the app does), clears "must
      change password", the failed sign-in counter, the two-factor secret and recovery codes, and the sign-in
      lockouts (`rate_limit_rlm`), all in one transaction. A SHA-256 of the file password is kept in
      `data/.plainkit-admin-password`, so a password changed in ChurchCRM stays until the file changes.
    - It has `stop_signal: SIGTERM`: the image stops Apache with SIGWINCH, which a shell ignores (the first test
      build needed 10 s to stop because of this).
  - `plainkit-churchcrm` (the app):
    - The upstream entrypoint is used. Before it, a shell line reads the password from the login file into
      `CHURCHCRM_ADMIN_PASSWORD`. Upstream uses this variable once, when the database schema is created on the
      first request, to set the Admin password instead of `changeme`. So the first sign-in works with the file
      password, there is no "change password" step, and the password is not in the container settings.
    - `CHURCHCRM_DISABLE_POSTHOG_TELEMETRY=1`. Upstream otherwise always sends error reports, install and upgrade
      events and system information to PostHog. The Settings page offers only "Default" and "Full", not off. With
      this variable the server and the browser code both send nothing. This was checked in the code
      (`TelemetryService::installProfile()` returns `test`, and `telemetry.min.js` skips `posthog.init`).
    - The upstream database variables (`CHURCHCRM_DB_*`) are not used, so the entrypoint does not rewrite
      Config.php and the database password is not in the environment.
    - tmpfs for `/tmp` (PHP sessions, so a restart signs everybody out), `/run/apache2`, `/var/lock/apache2` and
      `/var/cache/apache2`. Port 18201 is published to container port 8080.
- Health checks:
  - App: `curl` to `/` (302 to the sign-in page). The first one also creates the database schema.
  - Database: `healthcheck.sh --connect --innodb_initialized`.
  - Secrets: the files exist.
  - Init: the pre-start step finished.

## x86_64 results

| Check | Result |
|---|---|
| First install | all four containers healthy after 15 s. Init log: `program files copied from the image`, `Admin account ready` |
| Data folders | `secrets/` files 600, `include/Config.php` 600, `login/admin-password.txt` 644, all owned by 1000 |
| Anonymous API | `/api/persons/latest`, `/api/families/latest`, `/api/groups/`, `/api/events/`, `/api/person/1`, creating a group: 401 `No logged in user` |
| Anonymous pages | `/dashboard`, `/admin/settings`, `/people/person/new`: 302 to `/session/begin` |
| Anonymous files | a photo in `Images/Person/`, `/logs/`, `/Include/Config.php`, `/Include/SystemID.php`: 403 (the image's `.htaccess` files, copied into the volumes) |
| Wrong password, unknown user, forged session cookie | sign-in refused, forged cookie 401 |
| Right password | signed in, session cookie HttpOnly and host-only (domain = the IP used) |
| Logout, call after logout | 302, 401 |
| Address | the pages carry `http://<IP used>:18201` as the app address |
| Seed | church information (with coordinates, so nothing is geocoded), 4 families with 10 people, 1 person without family, 2 groups (4 members in one), 1 event: all saved and listed |
| Photo upload | made-up PNG uploaded through the API (200), returned to the signed-in user, 401 for anonymous users, stored in `images/Person/` (644) |
| Web UI (Chromium from another machine) | sign-in page, dashboard, people list, family, person, group, calendar, settings all load, no console errors |
| Requests to other sites | only `tile.openstreetmap.org` (the map on the family page). The privacy note says so. |
| Restart of the whole app | healthy again after 7 s, data kept, no files copied again |
| Restart of WSL (like a NAS reboot) | all containers came back healthy, data kept |
| Password set from the file (Password line edited, restart) | init log `the Admin password was set`, old password refused, new password signs in |
| Password changed in ChurchCRM (Account > Change Password), then restart | the new password still works, the file password is refused |
| Stop | 2.7 s, all containers exit 0 |
| Remove and install again (`down` / `up`, data folders kept) | healthy, people, families, groups and the changed password still there |
| Memory | app 112 MB, database 176 MB, secrets and init under 12 MB |
| Process user and capabilities | uid 1000 in all four containers, `CapEff` 0 in all of them (read from `/proc/<pid>/status` on the host) |
| Secrets in logs | neither database password nor the Admin password appears in the container logs or in the app's log files |
| Messages in the logs | Apache's `AH00558` (no ServerName), the access log, and the app's own info lines (`Installing ChurchCRM Schema`, sign-ins, 404s of wrong test URLs) |
| Outgoing connections of the app | none open (the update check to GitHub runs when an admin page asks for it) |

## aarch64 results (QEMU user emulation on the same host)

| Check | Result |
|---|---|
| Images | `churchcrm/crm`, `mariadb`, `busybox` all `arm64`, `uname -m` in the database container: `aarch64` |
| First start | MariaDB's entrypoint gives its temporary set-up server 30 s, too short under QEMU ("Unable to start server", a known limit of emulated MariaDB, not of real ARM hardware). The empty database files were therefore created once with the amd64 MariaDB image, then all four containers were started with the arm64 images on them: all healthy after 132 s, "program files copied from the image" |
| Anonymous access | API calls 401, pages 302 to `/session/begin`, creating a group 401 |
| Sign-in | wrong password and unknown user refused, file password works (first page `/admin/setup`), cookie HttpOnly, forged cookie 401, logout then 401 |
| Example data | church information, 4 families with 10 people, 1 extra person, 2 groups with members, 1 event, all created |
| Restart | healthy again after 47 s, all data kept |
| Password from the file | Password line changed and app restarted: the new password signs in |
| Memory | app 236 MB, db 176 MB, init 11 MB, secrets 5 MB (QEMU) |
| Stop | 3.5 s, all containers exit cleanly |

## Not tested

- E-mail (no SMTP server in this package), the member portal sign-in by e-mail, passkeys (they need HTTPS),
  two-factor sign-in, backup and restore, community plugins, the kiosk and the upgrade from older versions. They
  need outside services or a second device, and they stay off unless the user sets them up.
