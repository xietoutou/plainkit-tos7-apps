# Backdrop CMS 1.34.2 for TOS 7: test report

Package: `plainkit-backdrop` (x86_64 and aarch64: `backdrop:1.34.2-apache`, the Docker official image,
`mariadb:11.8.10-noble` and `busybox:1.37.0-musl` are published for both on Docker Hub). The images are used
unmodified (Backdrop CMS: GPL-2.0-or-later).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directories are owned by 1000:1000, then the images are pulled, created and started. The site was opened
from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- Three containers, all as `user: 1000:1000`:
  - `-secrets` (busybox, read-only, no capabilities): creates the database passwords and the hash salt
    (owner-only) and `login/admin-password.txt` with the user `admin`, the e-mail `admin@example.com` and a random
    20-character password (mode 644, readable with File Manager), then waits.
  - `-db` (MariaDB 11.8): database `backdrop`, utf8mb4.
  - the app (PHP 8.3 with Apache 2.4): read-only root filesystem, all capabilities dropped, `no-new-privileges`.
- The image's entrypoint writes an Apache config file and starts Apache as root on port 80. It is not used.
  Every start does this instead:
  - The database settings and the hash salt are passed in `BACKDROP_SETTINGS`, the variable Backdrop reads for
    server provided settings. `settings.php` stays unchanged.
  - Apache runs from a copy of its configuration in `/tmp/apache2` on port 8080 (published as 18142). The image's
    configuration has `AllowOverride None` for the web root, so Backdrop's `.htaccess` files (clean URLs, the rules
    that protect the files folder and core scripts) would not apply. The copy allows them and turns off directory
    listings.
- Site configuration: upstream keeps it in `files/config_<hash>/` inside the web root, where the hash comes from
  the default values in `settings.php`, so it is the same for every install of this image. In a first version of
  this package `files/config_<hash>/active/system.core.json` could be downloaded without signing in. The
  configuration is now kept in the `config` volume outside the web root (`config_directories` in
  `BACKDROP_SETTINGS`), and Apache also denies `files/config_*`.
- Writable places: `files`, `config`, and `modules`, `themes`, `layouts` (volumes, for added extensions), `/tmp`
  (tmpfs). The rest of the program folder is read-only.
- First start, instead of the web installer that any first visitor could complete: Backdrop's own command line
  installer (`core/scripts/install.sh`, standard profile) with the administrator from the file. The install log is
  checked for "Backdrop installed successfully". Then the update status, project installer and telemetry modules
  are turned off and the caches are rebuilt: they contact backdropcms.org, and the description says how to turn
  them on.
- Password reset: a file `reset-admin-password` in the login folder makes the next start set the password from the
  file for the user named in the file (or user 1 if that name is gone) through Backdrop's own user API. The script
  also unblocks the account, removes its sessions and clears the login flood table, then the file is removed.
- Mail: Backdrop uses PHP `mail()`, and the container has no mail program. The description says to add an SMTP
  module.
- Outbound connections: none seen in the browser. Update checks and telemetry are off after the install.

## Results

- Fresh install: the log shows `PlainKit: installed Backdrop CMS with the administrator admin and the password from
  login/admin-password.txt`, and the app is healthy about 20 s after start. The app container runs as uid 1000.
- Over plain HTTP from another machine:
  - The home page shows the standard profile (welcome hero and cards). Login with `admin` and the file password
    works. No console errors.
  - Status report: configuration storage `/config/active` and `/config/staging`, file system writable, cron run,
    `update.php` and `restore.php` protected. The warnings are "update notifications not enabled" (on purpose) and
    "trusted_host_patterns not configured" (upstream default, the NAS address is not known in advance).
  - A post "Rye bread is back on Saturdays" with text, tags and an uploaded image was created. It got the clean URL
    `/posts/rye-bread-is-back-on-saturdays`, and a visitor without an account sees the post and the image (a
    generated image style under `/files/styles/large/`).
- Without signing in:
  - `/admin/config`, `/admin/modules`, `/node/add`, `/user/1/edit` and `/user/register` answer 403.
  - `/core/install.php` shows "Backdrop already installed". `/core/update.php`, `/core/authorize.php`,
    `/core/cron.php` and `/core/scripts/install.sh` answer 403.
  - `/files/.htaccess` and `/files/config_*` answer 403, `/files/` 404 (no listing).
- Password change (My account, Edit, with the current password): the new password works, the old one is refused.
- Reset file: log `PlainKit: the password of admin was reset to the one in login/admin-password.txt`, the file is
  removed, the file password works and the changed one is refused. With user 1 renamed and blocked directly in the
  database, the reset fell back to user 1, unblocked it and removed its sessions.
- Reinstall (containers removed and created again with the same data): no new install. Data kept: the post, the
  image and the settings.
- Extensions: the final package was installed fresh again with the `modules`, `themes` and `layouts` volumes. The
  SMTP Authentication Support module from backdropcms.org (1.x-1.7.4) was unpacked into the `modules` folder. It
  was listed under Functionality, could be turned on, and its settings page opened. The update status, installer
  and telemetry modules were listed as off.
- Memory: about 60 MB for the app and 140 MB for MariaDB. `db` is about 190 MB after install (InnoDB files),
  `files` and `config` under 3 MB.

Screenshots (1366x860): `01-home.png` (home page as a visitor), `02-post.png` (the new post with its image),
`03-content.png` (content administration).
