# Joomla 6.2.2 for TOS 7: test report

Package: `plainkit-joomla` (x86_64 and aarch64: `joomla:6.2.2-php8.4-apache`, `mariadb:11.8.10-noble` and
`alpine:3.25.0` are published for both on Docker Hub). The application image is the Docker Official Image of
Joomla, unmodified.

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directory is owned by 1000:1000, then the images are pulled, created and started. The site and the
administrator were opened from another machine through the host's LAN IP over plain HTTP, the way users open it on
a NAS.

## Packaging notes

- Three containers: `-secrets` (Alpine, writes random database passwords and the first password of the
  administrator account `admin` to `login/admin-password.txt`, mode 644, readable with File Manager), `-db`
  (MariaDB 11.8, utf8mb4) and Joomla. All run as `user: 1000:1000`. The Joomla container has a read-only root
  filesystem, all capabilities dropped and `no-new-privileges`, with `/tmp`, `/var/run/apache2` and
  `/var/lock/apache2` as tmpfs. Port 8080 is published as 18121. The database port is not published.
- Install. The image's own entrypoint copies Joomla into `html` and runs the command line installer with the
  `JOOMLA_*` variables (site name, database, administrator `admin` with the password file), so the web installer is
  never shown and nobody can take over a fresh site. Apache starts only after the install.
- Apache runs as user 1000 on port 8080: the wrapper copies `/etc/apache2` to `/tmp`, changes the listening port and
  starts `apache2-foreground -d /tmp/apache2`. PHP limits (upload 128 MB, memory 512 MB, 300 s) come from an ini file
  in `/tmp` through `PHP_INI_SCAN_DIR`.
- Password reset. If a file named `reset-admin-password` exists in the `login` folder, the next start runs Joomla's
  own `cli/joomla.php user:reset-password` for `admin` with the password from the file and deletes the marker. This
  is described in the app description.
- Healthcheck: `curl /`, start period 600 s. The database check has a start period of 600 s too.
- Slow first start (6.2.2.2). The Joomla container no longer waits for compose to report the database healthy: it
  starts with the database and waits itself (up to 10 minutes, the log says "PlainKit: waiting for the database")
  until MariaDB accepts the `joomla` account, then installs. If the first database setup was cut off (the data folder
  has the `mysql` system schema but no `joomla` schema, so the account was never created), the database container
  empties `db` and runs the setup again ("PlainKit: the first database setup did not finish"). A finished database
  always has the `joomla` schema, so this never touches an existing site.

## Results

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` | check passed (x86_64 and aarch64 packages) |
| Start-up | fresh install healthy after about 10 seconds. `id` is `uid=1000`, writing to `/etc` fails (read-only), `html` is writable. Listening port in the container: 8080 |
| Site | the front page (screenshot 01) uses relative links only (no `localhost` or container address). `/installation` answers 404, `configuration.php` returns an empty body |
| Sign-in | `/administrator` from the LAN IP: wrong password "Username and password do not match or you do not have an account yet". `admin` with the password file opens the dashboard (screenshot 02), which reports "Joomla is up to date" |
| Anonymous access | administrator pages (for example Users) show only the login form. Web Services API `/api/index.php/v1/content/articles` and `/v1/users` answer 401. `/images/`, `/administrator/logs/` and `/tmp/` return a blank index page |
| Articles | article "Garden diary" created in the editor (screenshot 03), featured, and shown on the public front page |
| Media | `garden.jpg` uploaded in Content > Media (screenshot 04), stored in `html/images` |
| Global Configuration | site name changed to "Garden club" and saved: written to `configuration.php`, shown on the site |
| Folder permissions | System Information > Folder Permissions: 52 folders Writable. `configuration.php` is Unwritable on purpose (0444, Joomla's own setting) and saving the configuration still works |
| Extensions | language pack de-DE installed from update.joomla.org: "Installation of the language pack was successful" |
| Password change | changed in Users to a new password: after a restart the new one works and the file password is rejected |
| Password reset | `login/reset-admin-password` created, restart: the log shows "PlainKit: the password of admin was reset", the marker is deleted, the file password works and the changed one is rejected |
| Uninstall + reinstall (data kept) | the log shows "Existing Joomla installation found", the installer does not run again and the existing site and its data are kept |
| Clean reinstall | the final compose file was installed once more from empty folders: healthy after about 10 seconds, password file login works, wrong password rejected |
| Memory | about 90 MB for Joomla and 150 MB for MariaDB at rest. Image size: about 740 MB for `joomla` |
| Logs | no error or warning lines |
| Outbound requests | server: update.joomla.org and downloads.joomla.org (update checks, and language or extension installs started by the administrator). The statistics plugin sends nothing unless the administrator agrees (the test answered "No"). Browser: none (checked on the site, dashboard, articles, media and configuration) |

## 6.2.2.2: aarch64 start-up fix

Version 6.2.2.1 aarch64 was reported as "web UI unreachable" after installation. Reproduced with the arm64 images
under QEMU emulation: the first MariaDB setup was slower than the compose health window, so compose gave up and the
Joomla container stayed in the Created state (never started). The image's own entrypoint also stops when its
temporary server needs more than 30 s, which left a database without the `joomla` account after the restart.

| Check (6.2.2.2) | Result |
|---|---|
| aarch64 fresh install (QEMU) | arm64 images (`docker image inspect`), Joomla waited for the database, installed itself, healthy; `uname -m` aarch64, uid 1000. `/` and `/administrator/` answer 200. Browser: `admin` with the password file opens the Home Dashboard and Users lists admin, a wrong password is rejected |
| x86_64 fresh install | `docker compose up -d`: healthy after 27 s, `/` and `/administrator/` 200, uid 1000 |
| Restarts | database restarted, then Joomla restarted: healthy again after 6 s, pages 200 |
| Upgrade from 6.2.2.1 | site installed with the 6.2.2.1 compose file (76 tables), then started with 6.2.2.2: healthy after 12 s, still 76 tables, the database was not emptied, the old password file login works in the browser and a wrong password is rejected |
| Cut-off first setup | `db` holding only a `mysql` folder and no `joomla` schema: the log shows "the first database setup did not finish", the setup runs again and creates the `joomla` user, healthy after 13 s, pages 200 |

## Notes for users and reviewers

- The description (`important`) explains the sign-in as `admin` at `/administrator` with the password file (which
  keeps only the first password), the password reset marker, that the administrator e-mail is `admin@example.com`
  until changed, that mail needs SMTP settings, and backing up the app folder.
- Trademark: the Joomla! name is used under the Joomla! trademark rules. The package says it is not affiliated with
  or endorsed by Open Source Matters, Inc. or the Joomla! Project (description, `auth`), and uses its own icon
  instead of the Joomla! logo.
- Data: `DockerAppData/plainkit-joomla` (`html`, `db`, `secrets`, `login`).
- License: GPL-2.0-or-later (`LICENSE.txt` in the upstream repository).
- Icon: drawn for this package (a web page window), 8 elements.
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues
