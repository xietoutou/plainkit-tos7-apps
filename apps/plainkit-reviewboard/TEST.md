# Review Board 8.1 for TOS 7: test report

Package: `plainkit-reviewboard` (x86_64 and aarch64: `beanbag/reviewboard:8.1`, the official image by Beanbag
on Docker Hub for amd64 and arm64, plus `postgres:18.7-alpine3.25` and
`nginxinc/nginx-unprivileged:1.31.7-alpine3.24`). All images are used unmodified (Review Board: MIT, PostgreSQL:
PostgreSQL License, nginx: BSD-2-Clause).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directories are owned by 1000:1000, then the images are pulled, created and started. Review Board was
opened from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- Four services, all `user: 1000:1000`, all capabilities dropped, `no-new-privileges`:
  - `plainkit-reviewboard-secrets` (the Review Board image, read-only) creates the database password in
    `secrets/` (mode 600) and `login/admin-password.txt` (mode 644, readable with File Manager: user `admin`,
    e-mail `admin@example.com`, random password) on the first start, then idles. `/site` is a tmpfs there, so the
    image's `VOLUME /site` leaves no anonymous volume.
  - `plainkit-reviewboard-db` (PostgreSQL 18) with its data in `db/`.
  - `plainkit-reviewboard` (read-only root filesystem, gunicorn with 2 workers and 8 threads on 8080, not
    published). The image's user `reviewboard` is uid 1001; the container runs as 1000 with `HOME=/tmp` and
    `USER`/`LOGNAME` set, because Review Board looks up the name of the running user (`getpass.getuser()`).
  - `plainkit-reviewboard-web` (nginx unprivileged, read-only) on 8080, published as 18156: serves
    `site/htdocs/static`, `site/htdocs/media` and `site/htdocs/errordocs` and proxies the rest, as in Review
    Board's own Docker setup (the image itself only runs gunicorn).
- The image's start script is not used: it runs as root and installs the site with the administrator `admin` and
  the password `admin`. The package's start script:
  - first start: `rb-site install --noinput` with the administrator from the login file, PostgreSQL, a file cache
    in `/tmp/rb-cache`, `ALLOWED_HOSTS = ['*']`, then rewrites `settings_local.py` (mode 600) so that the database
    password is read from `/secrets/db_password` at runtime instead of being stored in the file,
  - later starts: `rb-site upgrade --copy-media` and `install-extension-media`, as the image does,
  - reset: a file named `reset-admin-password` in `login/` makes `rb-site manage shell` set the password from the
    login file, `is_active`, `is_staff` and `is_superuser` on the user from the file (created when missing) and
    delete its sessions and API tokens; the marker is removed.
- Server address: Review Board builds some links (file attachments, their thumbnails and downloads, e-mails) from
  its configured server name. The package installs with the placeholder `plainkit-reviewboard.invalid`, and nginx
  replaces `http://plainkit-reviewboard.invalid/` with the address in the browser (`sub_filter` and
  `proxy_redirect`), so these links work from the LAN IP, a host name or localhost. The API already uses the
  request's host. Once the admin sets the server under Administration, General Settings (needed for e-mail, as the
  description says), the placeholder disappears and nginx replaces nothing.

## Results

| Test | Result |
|---|---|
| Fresh install, both arches' compose valid (`build.py`, `check.sh`) | PASS |
| Healthy after first start (install, migrations, static files copied) | PASS, 15 s |
| All services run as uid 1000 (`id` in app and web: uid=1000) | PASS |
| `settings_local.py` mode 600, no database password in it | PASS |
| Log in from the LAN IP with the user name and password from the login file (web UI and API) | PASS |
| `admin` / `admin` refused | PASS (401) |
| Git repository on the NAS (`/site/data/repos/demo.git`) added as a repository | PASS |
| Admin creates a second user | PASS |
| Review request with a Git diff (original file fetched from the repository), published with a reviewer | PASS |
| Second user reviews: comment on a diff line that opens an issue, review published, issue counted | PASS |
| Side-by-side diff viewer and review page render with static files from nginx | PASS |
| File attachment upload: stored in `site/htdocs/media/uploaded`, download link and thumbnails use the LAN address, served 200 image/png | PASS |
| API token created and used | PASS |
| Self-registration page reachable (Review Board default, the description tells how to turn it off) | PASS |
| Uninstall keeping data, reinstall: healthy, admin session still valid, review request kept | PASS, 15 s |
| Reset: admin with a changed password and without admin rights, valid browser session and API token; marker, restart: changed password refused, file password works, admin pages open, old session and token rejected, other user untouched, marker removed | PASS |
| No anonymous volumes | PASS (0) |
| Memory | Review Board ~260 MB, PostgreSQL ~35 MB, nginx ~3 MB, secrets <1 MB |

## Notes for reviewers

- Since Review Board 8.1 the official image contains Power Pack, Beanbag's paid add-on, as an always-enabled
  extension (`reviewboard/extensions/base.py`: `always_enabled_extension_ids`). The header therefore shows
  "Unlicensed" and a trial offer. All open-source features of Review Board work without a license; the
  description says so.
- During the first install Power Pack logs `relation "rbpowerpack_licenseduser" does not exist` once, because the
  administrator is created before Power Pack's tables; the tables are created right after and nothing depends on
  it (the admin logs in and works normally). It comes from the order of `rb-site install`, which the image's own
  start script runs in the same way.
- The admin dashboard widget "Server Cache" shows "Cache Offline or Unavailable": it only reads memcached
  statistics. The file cache in `/tmp/rb-cache` is in use (files are written there).
- The admin dashboard loads Review Board news from reviewboard.org, and avatars are loaded from Gravatar.
- E-mail is off until an SMTP server is entered under Administration, E-Mail.
