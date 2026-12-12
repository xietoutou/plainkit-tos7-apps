# phpList 3.7.0 for TOS 7: test report

Package: `plainkit-phplist` (x86_64 and aarch64: `phplist/phplist:3.7.0`, the project's own image,
`mariadb:11.8.10-noble` and `busybox:1.37.0-musl` are published for both on Docker Hub). The images are used
unmodified (AGPL-3.0).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directories are owned by 1000:1000, then the images are pulled, created and started. The app was opened
from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- Three containers, all as `user: 1000:1000`:
  - `-secrets` (busybox, read-only, no capabilities): creates the database passwords and the phpList secret
    (owner-only) and `login/admin-password.txt` with the user `admin`, the e-mail `admin@example.com` and a random
    20-character password (mode 644, readable with File Manager), then waits.
  - `-db` (MariaDB 11.8): database `phplist`.
  - the app (PHP 8.2 with Apache 2.4): read-only root filesystem, all capabilities dropped, `no-new-privileges`.
- The image's own start script writes a helper into `/usr/bin`, starts cron as a system service and runs Apache
  on port 80, which needs root and a writable system folder. It is not used. Every start does this instead:
  - `config.php` (mode 600) is written to `/tmp` with the database settings, the secret, the upload, attachment
    and temporary folders, and an include of `config/settings.php`.
  - `config/settings.php` is created on the first start (mode 600) with commented examples for the SMTP server,
    user, password, port and encryption.
  - The database is set up with phpList's own command line (`-pinitialise`, `-pinitlanguages`), with the
    administrator from the file. Later starts do the same, and phpList skips what exists.
  - Apache runs from a copy of its configuration in `/tmp/apache2` on port 8080 (published as 18140). `/`
    redirects to `/lists/admin/`.
- Website address: phpList puts its "website" setting into every link in campaigns and confirmation e-mails. The
  command line setup stores the container's host name there, which would break every link. Each start removes that
  value when it is still the container host name, so the first visit to the admin pages stores the address the
  browser used (as with the web installer). It can be checked and changed under Config, Settings. The health check
  loads a static file, so it never stores `127.0.0.1`.
- The REST API (`/lists/api.php`) is denied. In 3.7.0 an API login rehashes the administrator password with a
  different algorithm, after which the web login refuses that password ("Incorrect password"). The admin pages do
  not need the API.
- Queue: a loop in the container runs `processqueue` every minute, so queued campaigns are sent without a cron
  job. Bounce processing stays manual (it needs a mailbox).
- Writable places: `config`, `attachments` and `images` (volumes), `/tmp` (tmpfs: config, sessions, Apache run,
  lock and log folders, updater work folders).
- Password reset: a file `reset-admin-password` in the login folder makes the next start set the password (the
  app's `sha256` hash) of the administrator with the user name in the file (or the oldest super user if that name
  is gone), enable the account and remove the file.
- Outbound connections, all from upstream: the dashboard and the login page load "phpList community news" from
  phplist.org, the admin pages check for updates at phplist.com, phpList downloads the list of top level domains
  for e-mail checks, the public pages show the "powered by" image from a CloudFront address, and the queue report
  e-mail links to resources.phplist.com. No data about lists or subscribers is sent.

## Results

- Fresh install: the database initialises, phpList creates its tables and the administrator, the log shows
  `PlainKit: website address not set yet (set it under Config, Settings before sending campaigns)`, and the app is
  healthy. The app container runs as uid 1000.
- Over plain HTTP from another machine:
  - `/` redirects (302) to `/lists/admin/`. The first visit stored `172.21.78.227:18140` as the website address.
  - Admin login with `admin` and the file password works. The dashboard, lists, subscribers and campaigns pages
    load.
  - A public list "Garden Club News" was created. Its subscribe page at `/lists/` works.
- Without a mail server, a public sign-up shows "sending confirmation failed", as upstream does.
- With a test SMTP server (Mailpit) set in `config/settings.php` and a restart:
  - A public sign-up sent the confirmation e-mail. Its link used the LAN address, and opening it showed
    "Thank you for confirming".
  - A campaign "Garden Club News - December" was queued ("Campaign queued"). Within a minute the queue loop sent
    it to the subscriber, with tracking links on the LAN address. The "campaign started" and "campaign finished"
    notices and the welcome e-mail were also delivered.
- Without signing in:
  - `/lists/admin/?page=initialise` shows only the login form. `/lists/updater/` answers "No permission".
  - `/lists/api.php` answers 403.
  - `/lists/config/config.php`, `/lists/admin/init.php`, `/lists/base/`, `/lists/texts/` and `/images/` answer
    403.
- Password change (Manage administrators, Update it, Yes): phpList sends a "New password" e-mail with a link. On
  that page the new password was set ("Your password was changed successfully"). The page shows an upstream
  console error ("Cannot read properties of undefined (reading 'length')") that does not stop it. The new password
  works, the old one is refused.
- Reset file: log `PlainKit: the password of admin was reset to the one in login/admin-password.txt`, the file is
  removed, the file password works and the changed one is refused.
- Reinstall (containers removed and created again with the same data): no new install. Data kept: both
  subscribers, both campaigns (one sent), the lists and the website address.
- Memory: about 30 MB for the app and 140 MB for MariaDB. `db` is about 186 MB after the tests (InnoDB files).

Screenshots (1366x860): `01-dashboard.png` (admin dashboard), `02-campaigns.png` (campaign list with the sent
campaign), `03-subscribe.png` (public subscribe page).
