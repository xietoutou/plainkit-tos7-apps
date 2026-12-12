# LimeSurvey 7.13.0 for TOS 7: test report

Package: `plainkit-limesurvey` (x86_64 and aarch64: `martialblog/limesurvey:7.13.0-261130-apache`, the image
maintained by Markus Opolka (martialblog) on Docker Hub for amd64 and arm64, and `mariadb:11.8.10-noble`). The
images are used unmodified (LimeSurvey Community Edition: GPL-2.0-or-later).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directories are owned by 1000:1000, then the images are pulled, created and started. The site was opened
from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- Three containers, all as `user: 1000:1000`:
  - `-secrets` (the LimeSurvey image, read-only, no capabilities): creates the database passwords and
    `login/admin-password.txt` with the user `admin`, the e-mail `admin@example.com` and a random 20-character
    password (mode 644, readable with File Manager). On every start it copies the image's own files of
    `application/config` (everything except `config.php` and `security.php`) into the `config` folder, so they
    stay current after an update, and gives the `upload` folder the image's default content once.
  - `-db`: MariaDB 11.8 with the database `limesurvey` (utf8mb4).
  - the app: read-only root filesystem, all capabilities dropped, `no-new-privileges`, `/tmp` and LimeSurvey's
    `tmp` folder as tmpfs.
- The image's start script runs Apache on port 80 and writes into the image. The package replaces it with its own
  start script as uid 1000:
  - `config/config.php` is written on the first start: MariaDB host, database and user, the password read from
    `/secrets/db_password` when PHP loads the file, table prefix `lime_`, InnoDB, path URLs.
  - First start (empty database): LimeSurvey's command line installer
    (`application/commands/console.php install`) with the administrator from the login file. Later starts run
    `console.php updatedb`, which does nothing when the database is up to date.
  - Apache runs from a copy of its configuration in `/tmp` on port 8080 (published as 18151), HTTP only, at most
    20 workers, PHP sessions in `/tmp`.
- Trusted hosts: at the first administrator login LimeSurvey writes `config/allowed_hosts.php` with the host of
  that request, and the admin pages answer 400 for any other host. This is upstream behaviour and is kept. The
  description tells users to add other names or IPs to that file. Because of it the healthcheck reads the public
  page `/index.php` (answers 200 for any host) instead of the admin login.
- Password reset: a file `reset-admin-password` in the login folder makes the next start create the user named in
  the file if it does not exist (as superadministrator), clear the failed login attempts and set its password
  with LimeSurvey's own `console.php resetpassword`. Then the marker is removed.

## Results

- Fresh install: the log shows `PlainKit: wrote config/config.php` and the install message with the administrator
  `admin` and the password from `login/admin-password.txt`. All containers healthy about 15 s after the database,
  the app runs as uid 1000. Listening: only 8080 in the container.
- Over plain HTTP from another machine: `/admin` with `admin` and the file password opens the dashboard. After that
  login the container stays healthy (the healthcheck does not depend on the trusted host list).
- Survey: LimeSurvey's bundled sample survey (`docs/demosurveys/ls7_Samplesurvey_en_de.lss`) was imported and
  activated in the web interface. The share link and QR code use the LAN address. Three responses were submitted
  from another machine, the results overview shows 3 full responses, statistics and the response list open.
- Another Host header: the admin login answers 400 (upstream's trusted host check), the survey page 200.
- Reset file: the admin password was changed with `resetpassword`, the file password was refused and the changed
  one accepted. Three wrong passwords showed the lockout message. After the marker and a restart the changed
  password is refused, the file password works and the lockout is cleared. With `User: boss` in the file (no
  such account) the reset created `boss` as superadministrator, its login opens the dashboard and User management
  lists `admin` and `boss`.
- Reinstall (containers removed and created again with the same data): no new install, `admin` and `boss` sign
  in, the survey answers 200, `allowed_hosts.php` and the survey's upload folder are kept.
- Memory: about 150 MB for the app and 130 MB for MariaDB when idle. The image is about 290 MB to download
  (950 MB unpacked).

Screenshots (bundled sample survey): `01-editor.png` (survey editor), `02-share.png` (activation and share dialog
with link and QR code), `03-results.png` (results overview).
