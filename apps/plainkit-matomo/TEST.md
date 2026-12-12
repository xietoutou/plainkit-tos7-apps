# Matomo 6.0.0 for TOS 7: test report

Package: `plainkit-matomo` (x86_64 and aarch64: `matomo:6.0.0-fpm-alpine`, `mariadb:11.8.10-noble`,
`nginxinc/nginx-unprivileged:1.31.7-alpine3.24` and `busybox:1.37.0-musl` are published for both on Docker Hub).
The application image is the Docker official image of Matomo, unmodified.

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directory is owned by 1000:1000, then the images are pulled, created and started. The app was opened from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- Four containers: `-secrets` (BusyBox, writes random database passwords and the first password of the super user
  `admin`, owner-only, plus `login/admin-password.txt`, mode 644, readable with File Manager), `-db` (MariaDB 11.8),
  Matomo (PHP-FPM) and `-web` (nginx). All run as `user: 1000:1000`; Matomo, `-web` and `-secrets` also with a
  read-only root filesystem, all capabilities dropped and `no-new-privileges`. Only nginx publishes a port
  (8080 as 18128).
- Program files. The image keeps Matomo in `/usr/src/matomo`. The start script copies it to the `html` folder when
  the version recorded in `state/version` differs from the image (first start and app updates), then runs
  `console core:update --yes` on an existing install. `config/config.ini.php` and plugins added from the Marketplace
  stay. Tested by setting the recorded version back: the files are copied again and the update reports "Everything is
  already up to date". The markers live in a separate `state` folder, so Matomo's file integrity check stays clean.
- First start. Matomo's own installer is run inside the Matomo container against PHP's built-in web server on
  `127.0.0.1` (the web container starts only after this, so nobody else can reach the installer): database
  connection, tables, the super user `admin` with the password from the secrets folder, a first website
  (`https://example.com`, UTC), Do Not Track respected and IP addresses anonymised. Then `console config:set` turns off
  the trusted host check (the NAS is opened by IP address or any of its names) and the one-click updater (updates come
  with the app package), and gives the no-reply and reply-to addresses a fixed domain (the default is built from the
  host name with its port, which is not a valid address, so the "password changed" notice failed with
  "Invalid address").
- Mail. The container has no mail server. PHP's `mail()` is set (through an ini file in `/tmp`,
  `PHP_INI_SCAN_DIR`) to discard messages instead of failing, so changing a password or inviting a user does not end
  in "Could not instantiate mail function". Mail is sent once an SMTP server is set in Matomo's general settings
  (Matomo then uses SMTP). The description tells users this.
- Web server: the nginx configuration published by Matomo, generated in `/tmp`. Only `index.php`, `matomo.php`,
  `piwik.php`, `js/index.php` and the Heatmap config endpoint go to PHP-FPM, other PHP files, `config`, `tmp`, `core`,
  `lang`, `libs`, `vendor`, `plugins` (except static assets), `misc`, `node_modules` and dot files answer 403.
- Password reset. If a file named `reset-admin-password` exists in the `login` folder, the start script sets the
  password of `admin` back to the one in the file (`password_hash(md5(...))`, as Matomo stores it), clears its
  two-factor secret and recovery codes and the brute force log, logs "PlainKit: the password of admin was reset" and
  deletes the marker. It retries for up to five minutes while the database starts.
- Healthchecks: the first-setup marker plus PHP-FPM listening on 9000 for Matomo, `matomo.php` through nginx for
  `-web`, `healthcheck.sh` for MariaDB, the secret files for `-secrets`.

## Results

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` | check passed (x86_64 and aarch64 packages) |
| Start-up | fresh install healthy after about 15 seconds. Log: "PlainKit: Matomo installed, super user admin created". `id` is `uid=1000` |
| Sign-in | from the LAN IP: `admin` with the password file opens the dashboard. A wrong password is refused ("The current password you entered is not correct") |
| Anonymous access | the API without a token answers "requires superuser access". `config/config.ini.php`, `tmp/`, `core/`, `lang/`, `vendor/`, plugin PHP files, `misc/` and `.htaccess` answer 403 |
| System check | Administration > Diagnostic > System Check: required items pass, private directories are not reachable, file integrity passes. Remaining notes are upstream recommendations: HTTPS, setting up cron archiving for large sites (browser-triggered archiving is on by default) and a GeoIP database for more accurate locations (the default provider guesses the country from the browser language) |
| Tracking | 79 page views from a script with five browser types, then 30 days of history (1608 hits with `cdt` and a token): visits, referrers, pages, devices and resolutions appear in the reports (screenshots 01 to 04). `console core:archive` runs without errors |
| Second user | `lena` added with view access to the website. She reads the reports, while listing users, adding a website, editing the website and making herself super user are refused |
| Password change | the admin password changed through the API: the new one signs in, the file password is refused, no mail error |
| Password reset | two-factor authentication turned on for admin (secret and a recovery code set in the database, sign-in then asks for a code), then `login/reset-admin-password` created and all containers restarted at once: the log shows "password reset waiting for the database", then "PlainKit: the password of admin was reset", the marker is deleted, the file password signs in without a code, the changed one is refused, the two-factor secret and recovery codes are gone |
| Uninstall + reinstall (data kept) | healthy again after about 10 seconds, the website, visits, users and the password unchanged, the setup is not repeated |
| Memory | about 50 MB for PHP-FPM, 160 MB for MariaDB and 4 MB for nginx at rest. Image size: about 178 MB for `matomo`, 337 MB for `mariadb`, 61 MB for nginx |
| Logs | no warnings or errors from Matomo or nginx (PHP-FPM notes that its user directive is ignored when not started as root). MariaDB notes that io_uring is not allowed by the host kernel and falls back |
| Outbound requests | browser: none on the pages checked (dashboard, reports, administration). Server: Matomo checks `api.matomo.org` for new versions and warms the Marketplace list from `plugins.matomo.org` during its scheduled tasks (upstream, described in the app description). Mail only after an SMTP server is set |

## Notes for users

- Tracking a public website needs Matomo reachable from the internet over HTTPS (reverse proxy). Sites on the home
  network work directly with `http://NAS-IP:18128`.
- The description lists the menu paths for the website settings, the tracking code and the SMTP settings.
