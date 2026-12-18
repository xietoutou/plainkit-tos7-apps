# Galette 1.3.3 for TOS 7: test report

Package: `plainkit-galette` (x86_64 and aarch64). Images, used unmodified and pulled from Docker Hub for amd64 and
arm64:

- `galette/galette:1.3.3-20261214`: the Galette image published by the Galette organisation on Docker Hub (built
  from https://github.com/galette/docker, GPL-3.0), with Galette 1.3.3 (https://github.com/galette/galette,
  GPL-3.0), PHP 8.4 and Apache from Debian, supercronic for the scheduled jobs and the official plugins
  activities, auto, events, fullcard, maps, objectslend and paypal. The dated tag never changes (the version tag is
  rebuilt every week).
- `mariadb:11.8.10-noble`: official MariaDB image, the database.
- `busybox:1.37.0-musl`: official BusyBox image, writes the random secrets on the first start.

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the images are pulled, created and started. Galette was used from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. The sample data in the
screenshots (six members with invented names and addresses, four membership fees) was entered for this test
through the Galette pages.

## Packaging notes

- Three containers: `plainkit-galette-secrets` (database passwords and the token for post contribution scripts in
  `secrets/`, mode 600), `plainkit-galette-db` (MariaDB) and `plainkit-galette` (Galette). Port 18193 to 8080.
- Everything runs as `1000:1000`. The Galette container has all capabilities dropped, `no-new-privileges` and a
  read-only root file system (`/tmp` and the PHP session folder as tmpfs). The image runs Apache as www-data
  (uid 33) on port 80, nothing in Galette needs that uid. `TZ=UTC`.
- `config.inc.php` (database settings and the script token) is written from `secrets/` at every start. The
  `config/` folder is a volume, so the optional upstream files (`behavior.inc.php`, `local_*.inc.php`) can be added.
- `data/` (photos, documents, attachments, exports, imports, caches, logs, plugin data and the plugin on/off
  markers) is a volume. The program and the bundled plugins stay in the image. Turning a plugin off on the Plugins
  page writes its marker into `data/plugins` and works with the read-only image.
- Install: upstream leaves the setup to a web installer, which is locked unless a `data/ENABLE_INSTALL` file
  exists. The start command runs Galette's own command line installer instead (`galette:install`) when the
  database has no Galette tables yet, with the super administrator from `login/admin-password.txt`, and then
  creates the tables of the bundled plugins (`galette:plugins:install-db --all`), which upstream leaves to the
  Plugins page (without them every request logs six "has not been installed" warnings).
- Sign-in: the start command
  - writes `login/admin-password.txt` (User `admin` and a random password) when the file is missing;
  - checks the file (User: at least 4 letters, digits, dot, dash, underscore, @, the upstream minimum length,
    Password: at least 10 characters, otherwise the container stops with a message);
  - when the file is new or changed (a SHA-256 of user and password is kept in `data/.plainkit/applied`), sets
    user name and password of the super administrator through Galette's own preferences code
    (`storeAdminCredentials`, with its checks), verifies the stored hash and removes a second factor of the super
    administrator with `galette:twofactor:reset`, so that the file always gives access back.
  A password changed in Galette (My information page of the super administrator) stays until the file is changed.
- Apache runs from a copy of its configuration in `/tmp` on port 8080, errors go to the container log, the access
  log is off. The upstream test script `webroot/post_contribution_test.php` is not served: it echoes the parameters
  it gets once a token matches, and the token in it is the same for every install.
- supercronic runs the upstream jobs: reminders every day at 8:30 (UTC here) and the mailing queue every
  15 minutes. Mail is off until a mail server is entered (upstream default).
- Upstream behaviour kept as is: self registration is on (visitors can sign up as members from the sign-in page,
  it can be turned off in the settings), the dashboard shows the Galette news feed from galette.eu, pages ask
  api.github.com for new releases (cached), the telemetry panel on the dashboard sends nothing until its buttons are
  clicked.
- Health check: the sign-in page through Apache on 8080.

## Results (x86_64)

- Fresh install: all three containers healthy after 15 s (pull excluded). The log shows the PlainKit lines about
  the new password file, the install and the super administrator from the file. The package's compose file and
  the tested one are identical (paths aside). All seven plugins are installed and active.
- `/` redirects to the sign-in page, `/dashboard` without sign-in redirects to it as well. `installer.php` shows
  only its checks page (installer locked), `post_contribution_test.php` answers 403.
- In the browser at the LAN address: the file password signs in, a wrong password shows "Login failed". Dashboard,
  member list, adding six members, a member record, membership fees and the contribution list, the Plugins page
  (turning PayPal off and on again) work. The pages load nothing from other sites.
- Restart: stop about 0.5 s (exit 0), healthy again after about 8 s, no PlainKit line, the password and the data
  are kept.
- Own password and another user name (`board`) written into the file: applied at the next start, the new
  credentials work, the old ones are refused.
- Password changed in Galette (form of the super administrator): the new password works, after a restart with the
  file unchanged it still works (no PlainKit line) and the file password is refused. A new password written into
  the file afterwards replaces it at the next start, the Galette password is then refused.
- Second factor: with a second factor stored for the super administrator, a changed file removes it at the next
  start ("the second factor of the super administrator was removed") and the file password signs in.
- Invalid file (a 5-character password, a user name with a space, a 2-character user name): the container stops
  with "PlainKit: login/admin-password.txt needs a Password line (at least 10 characters)" or "... needs a User line
  (at least 4 letters, digits, dot, dash, underscore or @)" and starts again once the file is fixed.
- Password reset: after deleting the file and restarting, a new random password for `admin` is written and works,
  the previous credentials are refused.
- Containers recreated (down and up): password and data kept, no PlainKit line.
- Logs: no password (file passwords, own password, database password) in the container log or in `data/logs`.
- Processes run as uid 1000 (Apache and supercronic).
- Memory: about 60 MB for Galette and 130 MB for MariaDB.

## Results (aarch64, QEMU)

Same compose file with the arm64 images (`docker image inspect` gives arm64 for all three, `uname -m` aarch64 in
the Galette and the MariaDB container).

- Under QEMU the first start of MariaDB fails with "Unable to start server": its entrypoint gives the temporary
  server that creates the database 30 s, too short for emulation, a known limit of emulated MariaDB that does not
  apply to real ARM hardware. For this test the empty database files were therefore created once with the amd64
  MariaDB image, then all three containers were started with the arm64 images on these files.
- Then: all three healthy after 76 s. Galette found no tables and installed itself with the super administrator
  from the new password file (same PlainKit lines as on x86).
- The file password signs in (redirect to `/dashboard`), a wrong password and `admin`/`admin` are refused.
- Restart: healthy again after 18 s, no PlainKit line, the file password still works.
- Other user name and password written into the file: applied at the next start ("password from
  login/admin-password.txt applied"), the new credentials work, the old ones are refused.
- No warning or error line in the Galette log. Memory under emulation: about 220 MB for Galette and 200 MB for
  MariaDB.

## Screenshots

1. `01-sign-in.png`: sign-in page.
2. `02-dashboard.png`: dashboard with the telemetry panel (nothing is sent until a button is clicked) and the
   Galette news.
3. `03-members.png`: member list with the state of dues.
4. `04-member.png`: a member record.
5. `05-contributions.png`: list of contributions.
6. `06-plugins.png`: the bundled plugins, all installed and active.
