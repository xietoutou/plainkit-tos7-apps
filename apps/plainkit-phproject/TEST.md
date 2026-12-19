# Phproject 1.8.10 for TOS 7: test report

Package: `plainkit-phproject` (x86_64 and aarch64). Images, used unmodified and pulled from Docker Hub for amd64
and arm64:

- `alanaktion/phproject:apache-1.8.10`: Phproject 1.8.10 (https://github.com/Alanaktion/phproject, GPL-3.0), the
  image the project publishes. It contains PHP 8.4 with Apache on port 80, user `www-data`.
- `mariadb:11.8.10-noble`: the database.
- `busybox:1.37.0-musl`: makes the secrets and the login file on the first start.

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the images are pulled, created and started. The app was used from
another machine through the host's LAN IP, the way users open it on a NAS. All projects, tasks and comments are
made-up test data (`tools/phproject_test.py seed`).

## Packaging notes

- Four containers, all running as `1000:1000`. All capabilities are dropped and `no-new-privileges` is set, except
  on the database, which is the official image unchanged. The app, the init step and the secrets step have a
  read-only root file system.
  - `plainkit-phproject-secrets` (busybox): on the first start it writes two random database passwords to
    `secrets/` (mode 600). When `login/admin-password.txt` is missing it writes it (644): `Username: admin` and
    `Password: Ph-` followed by 24 random hex characters. Then it idles.
  - `plainkit-phproject-db` (MariaDB 11.8, `MARIADB_*_FILE`). The health check allows 120 s plus 30 retries for
    the first start of a slow NAS.
  - `plainkit-phproject-init` (the app image). Phproject keeps its settings file (`config.php`), uploads, cache and
    log inside its program folder, so the whole program folder is the volume `app/`:
    - When the program files in the image differ from the last copy (first start, new image), it copies the
      program from the image into `app/` (owner-only files, umask 077). `config.php`, `uploads/` and `log/` are
      kept, the cache in `tmp/` is emptied. On an ordinary restart nothing is copied.
    - Two small changes are made to the copy, each time it is made:
      - Upstream bug (1.8.9 and 1.8.10): the page of a task without an assignee fails with HTTP 500
        "Undefined variable $owner_id" (a warning under PHP 8, which the framework turns into an error).
        In `app/view/issues/edit-form.html` the missing variable gets a default (`?? null`). Found in this test:
        the tasks made through the API have no assignee, and their pages failed before the change.
      - The themes load fonts from Google Fonts on every page view (`@import` in `css/*.css`). These lines are
        removed, so no request goes to Google and the pages use the device fonts (the CSS already lists
        Helvetica and Arial after the web font).
    - First start only: the upstream command line installer (`php install.php`) creates the tables and the account
      `admin` with a random throwaway password. Its `--disable-registration` flag does not work (PHP `getopt`
      returns `false` for a flag that is given, so public sign-up was stored as on and a test account could
      register itself). The init step therefore sets `site.public_registration` to 0 once after the install. An
      administrator can turn sign-up on again under Administration > Configuration > Advanced.
    - On every start it writes `config.php` (600) from the database password. The app address (`site.url`, used
      in links and e-mails) is built from the request's Host header, after checking that it is a plain host name
      or IP with an optional port. If it is not, `http://localhost:18202/` is used. So the app works under any IP
      or name of the NAS. The installer would store a fixed address.
    - Then, when the Password line of the login file changed since the last start, it sets that password on
      account 1 (`admin`): a bcrypt hash with `salt = 'bcrypt'`, the way Phproject stores passwords. A SHA-256 of
      the file password is kept in `app/uploads/.plainkit-admin-password` (600, and `uploads/` is denied to the
      web by the app's `.htaccess`), so a password changed in Phproject stays until the file changes.
    - It has `stop_signal: SIGTERM`: the image stops Apache with SIGWINCH, which a shell ignores.
  - `plainkit-phproject` (the app): a non-root Apache cannot listen on port 80, so the Apache configuration is
    copied to `/tmp` with `Listen 8080` and Apache is started with `-d /tmp/apache2` through the image's
    entrypoint. PHP gets `upload_max_filesize 128M` (the app's own limit, Max Upload Size, starts at 2 MB) and
    `expose_php Off`. umask 077, so uploads are owner-only. tmpfs for `/tmp`, `/run/apache2` and
    `/var/lock/apache2`. Port 18202 is published to container port 8080. Sessions are stored in the database, so
    a restart does not sign anybody out.
- Health checks:
  - App: `curl` to `/login`.
  - Database: `healthcheck.sh --connect --innodb_initialized`.
  - Secrets: the files exist.
  - Init: the pre-start step finished.

## x86_64 results

| Check | Result |
|---|---|
| First install | all four containers healthy after 10 s. Init log: `program files copied from the image`, `Phproject installed, public sign-up turned off`, `the admin password was set from login/admin-password.txt`, `admin account ready` |
| Data folders | `secrets/` files 600, `app/config.php` 600, program and uploads 600 / 700, `login/admin-password.txt` 644, all owned by 1000 |
| Anonymous API | `/issues.json`, `/issues/1.json`, `/issues/types.json`, `/user.json`, creating a task: 401. A made-up API key: 401 |
| Anonymous pages | `/`, `/issues`, `/issues/new`, `/admin`, `/admin/users`, `/user`: 302 to `/login` |
| Anonymous files | `/uploads/` and an uploaded file in it: 403. `/tmp/`, `/log/`, `/db/database.sql`, `/vendor/autoload.php`: 404 (the app's `.htaccess`). `/config.php`: 200 with an empty body (PHP runs it, nothing is printed) |
| Installer | `/install.php` shows "already installed", a POST to it changes nothing |
| Public sign-up | POST `/register`: 400. Before the package's change a test account could register and sign in |
| Wrong password, unknown user, `admin`/`admin`, wrong CSRF token | sign-in refused (wrong CSRF token: 400) |
| Right password | 302 to `/`, session cookie `phproj_token` HttpOnly, SameSite=Lax |
| Made-up session cookie, after logout | 302 to `/login` |
| API with the session only | 401 (upstream default: the API needs the account's API key). With the key from My Account: 200 |
| Seed | 3 projects, 5 tasks, 1 bug (the bug without an assignee), 1 comment, created through the API with the API key |
| Attachment | a text file uploaded to a task (302 back to the task), signed-in download 200 with the same bytes, anonymous download 302 to `/login`, direct path in `uploads/` 403, file stored 600 |
| Web UI (Chromium from another machine) | sign-in page, dashboard, task list, project, task, task without an assignee, new task, administration, users, my account all load |
| Requests to other sites | only `gravatar.com` (user pictures). Upstream builds one picture link wrongly (`/avatar/48-1.png` redirects to `http:https://gravatar.com/...`, 404), so that picture is just missing. No request to Google Fonts. |
| Restart of the whole app | healthy again after 6 s, data kept, no files copied again |
| Password set from the file (Password line edited, restart) | init log `the admin password was set`, new password signs in, old one refused |
| Password changed in Phproject (My Account), then restart | the new password still works, the file password is refused |
| Remove and install again (`down` / `up`, data folders kept) | healthy after 7 s, tasks and the changed password still there |
| Stop | 2.6 s, all containers exit 0 |
| Memory | app 26 MB, database 127 MB, secrets and init under 2 MB |
| Process user and capabilities | uid 1000 in all four containers, `CapEff` 0 in all of them (read from `/proc/<pid>/status` on the host) |
| Secrets in logs | neither database password nor the admin password appears in the container logs or in `app/log/` |
| Messages in the logs | the access log and Apache's start lines. Notices only for the 404 of the wrong picture link |
| Outgoing connections of the app | none open (the release check to api.github.com runs when the Administration page asks for it) |

## aarch64 results (QEMU user emulation on the same host)

| Check | Result |
|---|---|
| Images | `alanaktion/phproject`, `mariadb`, `busybox` all `arm64`, `uname -m` in the app container: `aarch64` |
| First start | MariaDB's entrypoint gives its temporary set-up server 30 s, too short under QEMU ("Unable to start server", a known limit of emulated MariaDB, not of real ARM hardware). The empty database files were therefore created once with the amd64 MariaDB image, then all four containers were started with the arm64 images on them: all healthy after 81 s, same four PlainKit lines as on x86 |
| Anonymous access, sign-in, sign-up | same results as on x86: API 401, pages 302 to `/login`, files 403 / 404, POST `/register` 400, wrong password / unknown user / `admin`/`admin` / wrong CSRF token refused, file password signs in |
| Seed and attachment | 9 tasks and projects and 1 comment created, attachment uploaded, signed-in download 200, anonymous download 302 to `/login` |
| Restart | healthy again after 97 s under emulation (the init step hashes the program files on each start to see whether the image changed, and the app health check runs every 15 s), all data kept |
| Password from the file | Password line changed and app restarted: `the admin password was set`, the new password signs in |
| Memory | app 189 MB, db 167 MB, init 11 MB, secrets 7 MB (QEMU) |
| Stop | 2.8 s, all containers exit 0 |

## Not tested

- E-mail: Phproject sends mail with PHP `mail()`, and the image has no mail program, so notifications, password
  reset mails and IMAP import (`cron/checkmail.php`, needs the PHP imap extension) do not work in this package.
  The description says so. The cron jobs (due date reminders, sprint updates) are not run.
- Backup and restore, plugins, the upgrade from older versions.
