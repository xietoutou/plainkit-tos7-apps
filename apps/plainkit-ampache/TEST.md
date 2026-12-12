# Ampache 8.5.0 for TOS 7: test report

Package: `plainkit-ampache` (x86_64 and aarch64: `ampache/ampache:nosql8.5.0`, the image published by the Ampache
project on Docker Hub for amd64, arm/v7 and arm64, `mariadb:11.8.10-noble` and `busybox:1.37.0-musl`). The
images are used unmodified (Ampache: AGPL-3.0).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directories are owned by 1000:1000, then the images are pulled, created and started. The site was opened
from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- Three containers, all as `user: 1000:1000`:
  - `-secrets` (busybox, read-only, no capabilities): creates the database passwords and
    `login/admin-password.txt` with the user `admin`, an e-mail and a random 20-character password (mode 644,
    readable with File Manager), then waits.
  - `-db` (MariaDB 11.8): database and user `ampache`, utf8mb4.
  - the app: read-only root filesystem, all capabilities dropped, `no-new-privileges`, `/tmp` as tmpfs.
- The image's own start script runs as root (supervisord with cron, Apache on port 80 and an inotify watcher), and
  without install variables it leaves Ampache's web installer open for the first visitor on the network. The
  package replaces it with its own start script as uid 1000:
  - first start: Ampache's command line installer `bin/installer install` with the database from the db service
    (only when `config/ampache.cfg.php` is missing and the database is empty, otherwise it stops with a message
    and does not touch the database), then `bin/cli admin:addUser` creates the administrator from the login file
    (its output, which repeats the password, is not logged) and `bin/cli run:addCatalog` adds a local catalog
    named `music` for the music folder (`/media`). `admin:addUser` exits 0 even when it fails, so a small PHP
    script using Ampache's User model checks that the user exists and sets the password.
  - Apache runs from a copy of its configuration in `/tmp`, on port 8080 (published as 18146), with directory
    listings turned off. PHP sessions are kept in `/tmp/sessions`.
  - Instead of cron, a loop in the container runs `run:cronProcess` every hour and `run:updateCatalog -cag` (add,
    clean, gather art) every night at 22:00 UTC, the same jobs as the image's cron file.
- Password reset: a file `reset-admin-password` in the login folder makes the next start set the password of the
  user named in the file with Ampache's User model (this also ends that user's sessions), give it administrator
  access and enable it. If no user has that name it is created (with the e-mail from the file, or
  `<name>@example.com` when another user already has that e-mail). Then the marker is removed.
- Outbound connections: none seen in the browser.

## Results

- Fresh install: the log shows `PlainKit: installed Ampache with the administrator admin and the password from
  login/admin-password.txt`, no password in the log. All containers healthy about 10 s after the start, the app
  runs as uid 1000. The footer shows Ampache 8.5.0.
- Music: three tagged MP3 files (artist Night Ferry, album Harbour Lights, genre Ambient, 30 s each) were copied
  into the music folder and the catalog was updated (`run:updateCatalog -c -a`). Albums lists Harbour Lights with
  3 songs, 2026, Ambient.
- Over plain HTTP from another machine (`isSecureContext` false): login with `admin` and the file password works.
  On the album page, Play starts the web player: the `audio` element streams from `/play/index.php?ssid=...`, not
  paused, at 18.8 s after a few seconds. The only console message is the browser refusing desktop notifications.
- Ampache API (`/server/json.server.php`): handshake with the file password works (3 songs, 1 album), the songs
  are listed and a stream URL answers 200 `audio/mpeg` with the whole file. A wrong password is refused
  (error 4701).
- Without signing in: `/index.php`, `/admin/index.php`, `/upload.php` and `/stream.php?action=download` redirect
  to the login page, `/server/json.server.php?action=songs` answers 401, `/play/index.php` 400 or 403 without a
  valid session, `/config/ampache.cfg.php`, `/themes/` and `/lib/` 403. The Subsonic endpoint `/rest/` answers
  only with an error without credentials.
- Password change (Preferences, Account): the new password works for the API, the file password is refused.
- Reset file: after the restart the log shows `PlainKit: the password of admin was reset to the one in
  login/admin-password.txt`, the marker is removed, the file password works and the changed one is refused.
  With the user name in the file changed to `boss` (no such user) the reset created `boss` as administrator
  (e-mail `boss@example.com`, as `admin@example.com` is taken) and its login works.
- Reinstall (containers removed and created again with the same data): no new install, the album and songs are
  kept and the login works.
- Memory: about 50 MB for Ampache (Apache with PHP) and 140 MB for MariaDB when idle. The image is about 320 MB
  to download.

Screenshots (1366x860): `01-player.png` (album page with the web player playing), `02-albums.png` (album list),
`03-catalogs.png` (Admin, Catalogs with the music catalog).
