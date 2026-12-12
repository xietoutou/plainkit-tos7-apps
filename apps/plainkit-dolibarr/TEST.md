# Dolibarr 23.0.4 for TOS 7: test report

Package: `plainkit-dolibarr` (x86_64 and aarch64: `dolibarr/dolibarr:23.0.4-php8.4`, `mariadb:11.8.10-noble` and
`alpine:3.25.0` are published for both on Docker Hub). The application image is the official image of the Dolibarr
project, unmodified.

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directory is owned by 1000:1000, then the images are pulled, created and started. The app was opened from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- Three containers: `-secrets` (Alpine, writes random database passwords, the instance key and the first password
  of the account `admin` to `login/admin-password.txt`, mode 644, readable with File Manager), `-db` (MariaDB 11.8,
  utf8mb4) and Dolibarr. All run as `user: 1000:1000`. The Dolibarr container has a read-only root filesystem, all
  capabilities dropped and `no-new-privileges`, with `/tmp`, `/var/run/apache2` and `/var/lock/apache2` as tmpfs.
  Port 8080 is published as 18122. The database port is not published.
- Start script. The image's `docker-run.sh` expects root (it writes its PHP settings into `/usr/local/etc/php`,
  changes the uid of `www-data` and runs `chown`). The wrapper makes a copy in `/tmp` that writes the PHP settings to
  `/tmp/php-conf.d` (read through `PHP_INI_SCAN_DIR`), and replaces `usermod`, `groupmod` and `chown` with no-op shell
  functions. The script edits the installer's SQL files before loading them, so on the first start these are copied
  to `/tmp/pk-mysql` and loaded from there. Otherwise the upstream script runs as is: it creates the tables, the
  account `admin` and `conf/conf.php` (mode 400), locks the installer with `documents/install.lock`, and on later
  starts upgrades the database when the image is newer. Apache listens on 8080 with a configuration copy in `/tmp`.
- Password storage. The image's database setup skips the installer step that turns on password encryption, so it
  stores `admin` as an unsalted MD5 hash and Dolibarr would keep passwords changed later in clear text (the `pass`
  column). Once, after the first setup, the wrapper writes the same settings as the official installer
  (`DATABASE_PWD_ENCRYPTED=1`, `MAIN_SECURITY_SALT`, `MAIN_SECURITY_HASH_ALGO=password_hash`) and stores the password
  of `admin` again through Dolibarr's own `User::setPassword` (marker `documents/.plainkit-security-set`). Result:
  `pass_crypted` is a `$2y$` bcrypt hash and `pass` is NULL, also after a password change in the UI.
- Same first-setup step: the upload limit of Dolibarr (`MAIN_UPLOAD_DOC`, 2 MB by default) is raised to the PHP limit
  of 128 MB, and the anonymous first-use ping to ping.dolibarr.org is turned off the same way the installer does when
  its ping checkbox is unchecked.
- Password reset. If a file named `reset-admin-password` exists in the `login` folder, the next start sets the
  password of `admin` back to the one in the file (through `User::setPassword`) and deletes the marker.
- Web address. Pages use relative links (`DOL_URL_ROOT` is empty), so the app works from any address. Absolute links
  (shared file links, links in e-mails, public pages) use `dolibarr_main_url_root`, which is `http://localhost:18122`
  until the user writes the NAS address into the optional file `conf/site-url.txt`. The value is checked against
  `^https?://host[:port][/path]$` and written into `conf.php` on the next start. Both are described in the app
  description.
- Healthcheck: `curl /index.php`.

## Results

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` | check passed (x86_64 and aarch64 packages) |
| Start-up | fresh install healthy after about 65 seconds (399 tables created). Log: "No table found, we launch initializeDatabase", "Activating module User... OK", "PlainKit: password encryption turned on and the password of admin stored with password_hash". `initdb.log` holds one message from the upstream SQL files (`Duplicate key name 'uk_code_region'`, the index already exists), nothing else. `id` is `uid=1000`, writing to `/var/www/html` and `/etc` fails (read-only). Listening port in the container: 8080 |
| Sign-in | from the LAN IP: wrong password "Bad value for login or password". `admin` with the password file opens the home page. No request goes to `localhost` |
| Company setup | Setup > Company/Organization: name, country Thailand, currency THB, town and e-mail saved (checked in `llx_const`) |
| Modules | Third parties, Products, Invoices, Commercial proposals and Agenda turned on in Setup > Modules/Applications (screenshot 04) |
| Business flow | two customers and two products created. Invoice with two lines (3 x 120 + 2 x 250 = 860 THB) created, validated as IN2612-0001 (screenshot 02). The PDF `documents/facture/IN2612-0001/IN2612-0001.pdf` holds the company, customer, lines and totals. The home page shows 1 unpaid invoice (screenshot 01) |
| Attachments | `garden.jpg` uploaded to the customer's Linked files: stored in `documents/societe/1/` with thumbnails (screenshot 03) |
| Anonymous access | `document.php` and `viewimage.php` for the invoice PDF and the attachment, lists and `phpinfo.php` show only the login form. `/conf/conf.php` returns an empty body. `/install/` says the install pages are disabled by `install.lock`. The REST API answers "Module Api must be enabled" (it is off). `/custom/` and `/documents/` return 404 |
| Password change | changed in Users & Groups: stored as bcrypt with `pass` NULL. After a restart the new password works and the file password is rejected |
| Password reset | `login/reset-admin-password` created, restart: the log shows "PlainKit: the password of admin was reset", the marker is deleted, the file password works and the changed one is rejected |
| Web address file | `conf/site-url.txt` with `http://172.21.78.227:18122/`: on the next start `dolibarr_main_url_root` in `conf.php` is that address (trailing slash removed), `conf.php` is mode 400 again |
| Uninstall + reinstall (data kept) | healthy again after about 10 seconds. The log shows "File /var/www/documents/install.lock exists and database exists so we cancel database init". The invoice, customers, products, attachment and password are unchanged |
| Clean reinstall | the final compose file was installed once more from empty folders: healthy, password stored as bcrypt, `MAIN_UPLOAD_DOC=131072`, ping marked disabled, password file login works |
| Memory | about 55 MB for Dolibarr and 150 MB for MariaDB at rest. Image size: about 970 MB for `dolibarr/dolibarr` |
| Logs | no error or warning lines in the container log |
| Outbound requests | server: www.dolistore.com only when an administrator opens Setup > Modules > Find external app/modules, and the SourceForge release feed on Admin Tools > Upgrade. The first-use ping is off. Browser: none (checked on home, setup, modules, third parties, products, invoices, files and upgrade pages) |

## Notes for users and reviewers

- The description (`important`) explains the sign-in as `admin` with the password file (which keeps only the
  first password), the first steps (company, modules), that e-mail needs SMTP, the password reset marker, the
  optional `site-url.txt`, and backing up the app folder.
- Name: the package says it is not affiliated with or endorsed by the Dolibarr project or the Dolibarr Foundation
  (description, `auth`), and uses its own icon instead of the Dolibarr logo.
- Data: `DockerAppData/plainkit-dolibarr` (`documents`, `db`, `conf`, `custom`, `secrets`, `login`).
- License: GPL-3.0-or-later (`COPYING` in the upstream repository, source headers say "version 3 of the License, or
  (at your option) any later version").
- Icon: drawn for this package (a document with a bar chart), 9 elements, 0.8 KB.
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues
