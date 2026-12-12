# mosparo 1.5.16 for TOS 7: test report

Package: `plainkit-mosparo` (x86_64 and aarch64: `mosparo/mosparo:v1.5.16-alpine`, the project's own image, is
published for both on Docker Hub). The image is used unmodified (MIT).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directories are owned by 1000:1000, then the image is pulled, created and started. The app was opened
from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- One container as `user: 1000:1000` (PHP 8.3 FPM with nginx, Alpine): read-only root filesystem, all capabilities
  dropped, `no-new-privileges`.
- The image's start script runs as root: it changes owners in the data folder, makes symlinks in the program
  folder, starts cron as a system service and runs nginx on port 80. It is not used. Every start does this instead:
  - The settings file (`env.mosparo.php`) is read from the config folder (`MOSPARO_CONFIG_FILE_PATH`, an upstream
    option). `var` (SQLite database, rule packages, cache, logs) and `public/resources` (style sheets generated per
    project) are volumes. Files are created owner-only (umask 077), the settings file and the database are mode 600.
  - php-fpm starts in the background, nginx runs from a copy of its configuration in `/tmp/nginx` on port 8080
    (published as 18141), with its temp folders in `/tmp`.
  - A loop in the container runs the image's daily cron jobs (`mosparo:cleanup-database`,
    `mosparo:rule-package:refresh`) at 03:00.
- First start, instead of the web setup wizard that any first visitor could complete: the same steps as the wizard
  are run from the command line. The settings file gets the SQLite database, the name, a new encryption key and
  secret. Then `doctrine:migrations:migrate`, the administrator with `mosparo:user:create` (e-mail
  `admin@example.com`, role admin, the random password from `login/admin-password.txt`), and the installed flags.
  Later starts run the migrations only.
- Proxy headers are trusted only from the container itself (`TRUSTED_PROXIES=127.0.0.1`, the image trusts every
  client), so a client cannot fake its IP address for the login limits, lockouts and IP rules.
- The health check uses mosparo's own health API, allowed only from `127.0.0.1` (`MOSPARO_HEALTH_ALLOW_LIST`).
  Self-update is off, as in the image (`MOSPARO_UPDATES_ENABLED=0`).
- Password reset: a file `reset-admin-password` in the login folder makes the next start do the following.
  - The administrator with the e-mail in the file is chosen, or the oldest administrator if that e-mail is gone.
  - Its two-factor login is turned off and all sessions are removed.
  - The password is set with `mosparo:user:create --update`, then the file is removed.
- Outbound connections: none seen in the browser (admin pages and the protected form load everything from mosparo).
  Update checks are off. Rule packages and the GeoIP2 database are only downloaded when the user sets them up.

## Results

- Fresh install: the log shows `PlainKit: installed mosparo with the administrator admin@example.com and the
  password from login/admin-password.txt`, the app is healthy about 10 s after start and runs as uid 1000.
- Over plain HTTP from another machine:
  - `/` redirects to the login page. Login with the file e-mail and password works. No console errors.
  - A project "Bakery contact form" was created with the wizard (design, security features, connection details).
    The connection details show the LAN address of mosparo.
- Protected form: a contact form on a test website at `http://172.21.78.227:18199` (served on the LAN) with the
  mosparo box, the project's host set to `172.21.78.227:18199`:
  - A normal message: the box showed "Your data is valid", the form was sent with the submit and validation
    tokens. mosparo's own PHP API client (from the image) verified it: submittable, all three fields valid.
  - The same tokens a second time: "Submit token not found or not valid".
  - A message changed after the check: not submittable, the changed field "Field not valid".
  - With a word rule "casino": the box showed "Your data was caught by our spam protection" and the form was not
    sent. The submission list shows it as spam (10 / 5) with the rule that matched and the real client IP.
  - Without the port in the project host, the browser refuses the requests (CORS). This is how mosparo matches
    hosts, the TOS 7 description says to add the port.
  - Proof of work needs `crypto.subtle`, which browsers only offer on HTTPS (or localhost) pages: with it on, the
    box failed on the plain HTTP test website ("Cannot read properties of undefined (reading 'digest')"). With it
    off, everything above works over plain HTTP. The description says that this option needs HTTPS.
- Without signing in:
  - `/project/` and `/administration/` redirect to the login page.
  - `/setup/`, `/setup/database`, `/setup/other`, `/setup/install` and `/setup/install-continuation` answer 403
    (also for POST).
  - `/api/v1/health/check` answers 404 from the LAN (allowed only from inside the container),
    `/api/v1/statistic/by-date` 400 (needs the API keys), `/cron-jobs/execute` 400 (web cron off).
  - `/.env`, `/composer.json`, `/config/env.mosparo.php` and the database path answer 404, `/resources/` 403.
- Password change (Account, Change password): the new password works, the old one is refused.
- Reset file: log `PlainKit: the password of admin@example.com was reset to the one in login/admin-password.txt`,
  the file is removed, the file password works and the changed one is refused. With the administrator's e-mail
  changed to another address and a two-factor secret set, the reset found that account, cleared the two-factor
  secret and all sessions, and the login with the new e-mail and the file password worked without a code.
- Reinstall (container removed and created again with the same data): no new install. Data kept: the project, the
  rule and the four submissions.
- Memory: about 75 MB. `var` is about 5 MB after install (mostly the cache).

Screenshots (1366x860): `01-dashboard.png` (project dashboard), `02-form.png` (test website form with the mosparo
box checked), `03-submission.png` (a spam submission with the matching rule).
