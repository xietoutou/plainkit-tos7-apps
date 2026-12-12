# GLPI 12.0.3 for TOS 7: test report

Package: `plainkit-glpi` (x86_64 and aarch64: `glpi/glpi:12.0.3`, the official image of the GLPI project on
Docker Hub for amd64 and arm64, and `mariadb:11.8.10-noble`). The images are used unmodified (GLPI:
GPL-3.0-or-later).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directories are owned by 1000:1000, then the images are pulled, created and started. The site was opened
from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- Three containers, all as `user: 1000:1000`:
  - `-secrets` (the GLPI image, read-only, no capabilities): creates the database passwords and
    `login/admin-password.txt` with the user `glpi` and a random password (mode 644, readable with File Manager).
    `/var/glpi`, declared as a volume by the image, is a tmpfs here, so no anonymous volume is left behind
    (tested: no volume after install and reinstall).
  - `-db`: MariaDB 11.8 with the database `glpi` (utf8mb4).
  - the app: read-only root filesystem, all capabilities dropped, `no-new-privileges`, `/tmp` as tmpfs.
- The image keeps the program in `/var/www/glpi` and everything GLPI writes in `/var/glpi` (config, files,
  marketplace, logs): that folder is the `glpi` folder on the NAS.
- The image's start command is supervisord with Apache on port 80, and `/usr/sbin/apache2` carries the file
  capability `cap_net_bind_service`. With all capabilities dropped such a binary cannot be executed. The package's
  start script copies Apache's configuration and the binary to `/tmp` (the copy has no file capability) and runs
  it on port 8080 (published as 18152), at most 20 workers.
- First start (no `config/config_db.php`): GLPI's own command line installer (`database:install`, telemetry off).
  A new GLPI has four accounts with known passwords (glpi/glpi, tech/tech, normal/normal, post-only/postonly):
  - the password of the super-administrator `glpi` is set to the one in the login file,
  - `tech`, `normal` and `post-only` are disabled (tested: `tech`/`tech` gets "your account was deactivated"),
  - the demonstration figures of the dashboards are turned off (`is_demo_dashboards`): they also appear above
    the ticket list (1.5K tickets on an empty install) without being marked as demonstration data.
- Later starts run `database:update`, as the image's own start script does.
- GLPI's scheduled tasks: `front/cron.php` runs every minute in the app container (the image runs the same in a
  supervisord program). `glpi_crontasks` shows the tasks running.
- Password reset: a file `reset-admin-password` in the login folder makes the next start set the password of the
  user named in the file (bcrypt written to the database: GLPI's `user:reset_password` refuses a password that
  was used before, so a reset to the file password failed when it was still the current one), enable the
  account, take it out of the trash, turn off its two-factor authentication (`security:disable_2fa`), remove its
  "remember me" tokens and its session files (`security:session:revoke` stops with an error on the command line
  in 12.0.3). A user that does not exist yet is created (`user:create`) and gets the profile Super-Admin on the
  root entity, recursive (`user:grant`), as its default profile. A failed reset is written to the log and GLPI
  starts anyway. Then the marker is removed.
- Outbound connections: telemetry is off. The marketplace task `checkAllUpdates` (daily) looks for updates of
  installed plugins. The description says so.

## Results

- Fresh install: the log shows `PlainKit: installed GLPI, the password of glpi is the one in
  login/admin-password.txt, the default accounts tech, normal and post-only are disabled`. All containers healthy
  25 s after start, the app runs as uid 1000. Listening: only 8080 in the container.
- Over plain HTTP from another machine: login with `glpi` and the file password opens the dashboard. Setup,
  General and the user list ask for the password again first (GLPI 12's re-authentication) and then open.
- Assets and service desk: 4 computers with serial numbers and 3 tickets were added in the web interface, one
  ticket with an attached text file. The attachment is stored under `glpi/files` (uid 1000), the dashboard shows
  4 computers and 3 tickets. No response with status 400 or higher during these steps.
- Reset file:
  - with the password unchanged: reset succeeds, a browser session saved before is signed out,
  - after changing the password to another one (the file password is refused, the changed one accepted): after
    the marker and a restart the log shows `PlainKit: the password of glpi was reset to the one in
    login/admin-password.txt, the account is enabled, two-factor authentication is off and its sessions were
    ended`, the changed password is refused, the file password works and the saved session is signed out,
  - with `User: boss` in the file (no such account): `boss` is created with Super-Admin (recursive) and signs in,
  - `boss` moved to the trash (`user:delete`), then the reset: back out of the trash and able to sign in.
- Reinstall (containers removed and created again with the same data): no new install and no reset, the 4
  computers, 3 tickets and the document are kept.
- Memory: about 150 MB for the app and 240 MB for MariaDB. The image is about 344 MB to download.

Screenshots: `01-dashboard.png` (dashboard of the test data), `02-ticket.png` (ticket with an attachment),
`03-computers.png` (computer list).
