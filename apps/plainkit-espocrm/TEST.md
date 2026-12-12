# EspoCRM 9.3.12 for TOS 7: test report

Package: `plainkit-espocrm` (x86_64 and aarch64: `espocrm/espocrm:9.3.12-apache`, `mariadb:11.8.10-noble` and
`alpine:3.25.0` are published for both on Docker Hub). The application image is the official image of the EspoCRM
project, unmodified.

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directory is owned by 1000:1000, then the images are pulled, created and started. The app was opened from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- Four containers: `-secrets` (Alpine, writes random database passwords and the first password of the account
  `admin` to `login/admin-password.txt`, mode 644, readable with File Manager), `-db` (MariaDB 11.8, utf8mb4),
  EspoCRM (Apache + PHP) and `-daemon` (same image, runs the image's own `docker-daemon.sh` for the scheduled jobs:
  e-mail fetching, reminders, notifications, clean-up). All run as `user: 1000:1000`. The EspoCRM and daemon
  containers have a read-only root filesystem, all capabilities dropped and `no-new-privileges`, with `/tmp` (and for
  Apache `/var/run/apache2`, `/var/lock/apache2`) as tmpfs. Port 8080 is published as 18123. The database port is
  not published.
- Install. The image's own entrypoint copies EspoCRM into `html` and runs the command line installer
  (`install/cli.php`) with the database settings and the account `admin` with the password file, so the web installer
  is never shown (`/install/` redirects to the app). On later starts it upgrades when the image is newer. Its last
  step gives some folders to `www-data` with `chown`, which only root may do: everything already belongs to 1000, so
  `chown` is replaced by a no-op shell function. Apache runs on 8080 with a configuration copy in `/tmp`.
- Site URL. The installer needs a site URL, `http://localhost:18123` is given. Pages and the API use relative links,
  so the app works from any address. The site URL is only used for links in e-mails and notifications, and it is a
  normal setting in Administration > Settings. The package does not set it again on later starts. Both are described
  in the app description.
- Password reset. If a file named `reset-admin-password` exists in the `login` folder, the next start runs EspoCRM's
  own `command.php set-password admin` with the password from the file and deletes the marker.
- Healthchecks: `curl /` for EspoCRM, `data/config.php` present for the daemon.

## Results

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` | check passed (x86_64 and aarch64 packages) |
| Start-up | fresh install healthy after about 10 seconds. Log: `Run "install" action`, `Start EspoCRM installation`, `End EspoCRM installation`. `id` is `uid=1000` in both containers, writing to `/etc` and `/usr/src` fails (read-only). Listening port in the container: 8080 |
| Sign-in | from the LAN IP: wrong password stays on the login form (API 401). `admin` with the password file opens the home page. The password is stored as a `$2y$` bcrypt hash. No request goes to `localhost` |
| Anonymous access | `/data/`, `/data/config.php`, `/data/config-internal.php`, `/data/upload/`, `/data/logs/`, `/application/`, `/custom/`, `/vendor/`, `/client/` and `/.htaccess` answer 403. The API (`/api/v1/App/user`, `/api/v1/User`) and the download entry point answer 401 |
| CRM records | two accounts, a contact linked to an account, two opportunities (screenshot 01, Kanban), a meeting and a call (screenshot 04, calendar) created |
| Attachments | a stream post with `garden.jpg` on the account: stored in `html/data/upload/` with a thumbnail and shown in the stream (screenshot 02) |
| Scheduled jobs | the daemon runs the jobs: 188 jobs with status Success in the first 10 minutes, none failed |
| Site URL | changed in Administration > Settings to the LAN address: written to `data/config.php` and still there after a reinstall |
| Password change | changed on the user page (Change Password, with the current password): after a restart the new password answers 200 and the file password 401 |
| Password reset | `login/reset-admin-password` created, restart: the log shows "PlainKit: the password of admin was reset", the marker is deleted, the file password answers 200 and the changed one 401 |
| Uninstall + reinstall (data kept) | healthy again after about 10 seconds, no install or upgrade step runs. Accounts, contact, opportunity, attachment, site URL and password are unchanged |
| Memory | about 60 MB for EspoCRM, 30 MB for the daemon and 175 MB for MariaDB at rest. Image size: about 650 MB for `espocrm/espocrm` |
| Logs | container log: no errors apart from the two 403 lines caused by the anonymous access test. `data/logs`: one warning while the first cache was built (`unlink(data/cache/...): No such file or directory`) |
| Outbound requests | server: the upstream scheduled jobs "Check for New Version", "Check for New Versions of Installed Extensions" and "Sync Currency Rates" (they can be turned off in Administration > Scheduled Jobs), and e-mail servers once accounts are set up. Browser: the Administration page shows EspoCRM's news panel, an iframe from `s.espocrm.com` (upstream default, it gets the version number and the stylesheet address). Nothing else on the pages checked (home, accounts, contacts, opportunities, calendar, settings) |

## Notes for users and reviewers

- The description (`important`) explains the sign-in as `admin` with the password file (which keeps only the first
  password), changing the Site URL to the NAS address, that e-mail needs SMTP, the password reset marker, the second
  container for scheduled jobs, and backing up the app folder.
- Name: the package says it is not affiliated with or endorsed by EspoCRM, Inc. (description, `auth`), and uses its
  own icon instead of the EspoCRM logo. The "EspoCRM" notice in the app's footer is kept, as section 7(b) of its
  license asks.
- Data: `DockerAppData/plainkit-espocrm` (`html`, `db`, `secrets`, `login`).
- License: AGPL-3.0-or-later (`LICENSE.txt`, source headers say "version 3 of the License, or (at your option) any
  later version").
- Icon: drawn for this package (a contact card with a check mark), 10 elements, 0.9 KB.
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues
