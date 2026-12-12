# Group-Office 26.0.67 for TOS 7: test report

Package: `plainkit-groupoffice` (x86_64 and aarch64: `intermesh/groupoffice:26.0.67`, the image published by
Intermesh on Docker Hub for amd64 and arm64, `mariadb:11.8.10-noble` and `busybox:1.37.0-musl`). The images are
used unmodified (Group-Office Community: AGPL-3.0).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directories are owned by 1000:1000, then the images are pulled, created and started. The site was opened
from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- Three containers, all as `user: 1000:1000`:
  - `-secrets` (busybox, read-only, no capabilities): creates the database passwords and
    `login/admin-password.txt` with the user `admin`, the e-mail `admin@example.com` and a random 20-character
    password (mode 644, readable with File Manager), then waits.
  - `-db`: MariaDB 11.8 with the database `groupoffice` (utf8mb4).
  - the app: read-only root filesystem, all capabilities dropped, `no-new-privileges`, `/tmp` as tmpfs.
- The image's start script runs as root, Apache listens on 80 and 443, and the web installer is open for the
  first visitor. The package replaces it with its own start script as uid 1000:
  - `config/config.php` is written on the first start: database host, name and user, the password read from
    `/secrets/db_password` at run time, files in `/var/lib/groupoffice` (the `data` folder), temporary files in
    `/tmp/groupoffice`.
  - First start (empty database): the steps of Group-Office's `install/install.php` run from the command line
    (installer with the administrator from the login file, the legacy modules that install automatically, the
    two cron jobs the web installer adds). Two additions:
    - the administrator's personal calendar is created (the administrator is saved before the calendar module
      is installed, so the web installer leaves it without one, users added later get one automatically),
    - the question "Do you want to generate some fake demonstration data?" that the web client shows the
      administrator after the first login is marked as answered: the demo data adds a user `demo` with the
      password `demo` (tested: it can sign in over DAV).
  - Later starts run `cli.php core/System/upgrade`, which does nothing when the database is up to date.
  - Apache runs from a copy of its configuration in `/tmp` on port 8080 (published as 18150), HTTP only (the
    443 site and mod_ssl are left out), at most 20 workers, PHP sessions in `/tmp`.
  - Instead of cron, a loop runs `cron.php` every minute.
- The healthcheck reads the static file `/robots.txt`. Group-Office stores the address of the first web request
  as its URL (used in links in e-mails and for CalDAV): with a PHP page in the healthcheck it stored
  `http://127.0.0.1:8080/`. Now the first visit from a browser sets it (tested: `http://<LAN IP>:18150/`), and it
  can be changed under System settings, General.
- Password reset: a file `reset-admin-password` in the login folder makes the next start set the password of the
  user named in the file (Group-Office's own `User::setPassword`), enable the account, remove its two-factor
  secret (`otp_secret`, and `googleauth_secret` from older versions when present) and delete its session tokens. A user that does not
  exist yet is created in the Admins group. Then the marker is removed.
- Outbound connections: the `pwned` module, installed by default upstream, checks a new password against Have I
  Been Pwned with the first five characters of its SHA-1 hash. It can be turned off under System settings,
  Modules. The description says so.

## Results

- Fresh install: the log shows `PlainKit: wrote config/config.php` and `PlainKit: installed Group-Office with the
  administrator admin and the password from login/admin-password.txt`. All containers healthy about 15 s after
  the database, the app runs as uid 1000. Listening: only 8080 in the container.
- Login page and DAV: `/dav/` answers 401 without credentials and with a wrong password.
- Over plain HTTP from another machine: login with `admin` and the file password opens the start page, the
  System settings window follows (upstream's welcome step) with the URL `http://<LAN IP>:18150/`. No question
  about demo data. The Calendar shows the administrator's calendar.
- With upstream's demo data generated once (in a first test run, before the question was turned off): address
  book, calendars, tasks and notes are filled, see the screenshots.
- CalDAV: `/.well-known/caldav` redirects to `/dav`, the principal lists the calendar home, an event put into
  the administrator's calendar (`PUT /dav/calendars/admin/c-<id>/<name>.ics`) is stored (row in
  `calendar_event`) and read back.
- WebDAV: a file put to `/webdav/admin/hello.txt` is stored in `data/users/admin/hello.txt` (uid 1000) and read
  back.
- Cron: `core_cron_job` shows the jobs running every few minutes (EmailAlerts, RefreshDav, ClearExpired ...).
- Reset file: the admin password was changed to another one, after the restart the log shows `PlainKit: the
  password of admin was reset to the one in login/admin-password.txt, its sessions were signed out`, the marker is
  removed, the file password works (207) and the changed one is refused (401). A session token from a browser
  login is deleted. With `User: boss` in the file (no such account) the reset created `boss` in the Admins group
  and its login opens the start page.
- Reinstall (containers removed and created again with the same data): no new install, the event, the file and
  the user `boss` are kept.
- Memory: about 85 MB for the app and 170 MB for MariaDB when idle. The image is about 400 MB to download
  (1.15 GB unpacked).

Screenshots (1366x860, upstream's demo data): `01-calendar.png` (month view with appointments),
`02-addressbook.png` (contacts and organizations), `03-tasks.png` (task list).
