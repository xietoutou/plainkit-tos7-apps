# phpIPAM 1.9.3 for TOS 7: test report

Package: `plainkit-phpipam` (x86_64 and aarch64: `phpipam/phpipam-www:v1.9.3`, `mariadb:11.8.10-noble` and
`alpine:3.25.0` are published for both on Docker Hub). The application image is the official image of the phpIPAM
project (phpipam-docker), unmodified.

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directory is owned by 1000:1000, then the images are pulled, created and started. The app was opened from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- Four containers: `-secrets` (Alpine, writes random database passwords and the first password of the account
  `Admin` to `login/admin-password.txt`, mode 644, readable with File Manager), `-db` (MariaDB 11.8, utf8mb4),
  phpIPAM (Apache + PHP) and `-scan` (same image, runs phpIPAM's own scan scripts). All run as `user: 1000:1000`.
  The phpIPAM and scan containers have a read-only root filesystem, all capabilities dropped and
  `no-new-privileges`, with `/tmp`, `/run/apache2` and the two import upload folders as tmpfs. Port 8080 is published
  as 18124. The database port is not published.
- Apache. The image starts Apache as root on port 80 (plus an HTTPS virtual host on 443). Here Apache runs as 1000
  from a copy of its configuration in `/tmp`, on port 8080, without the HTTPS, UserDir and server-info parts. The
  phpIPAM virtual host and its `.htaccess` rules are unchanged. The image's start script also writes the timezone
  into `/etc`. Here `TZ` (default `UTC`) goes into an ini file in `/tmp` through `PHP_INI_SCAN_DIR`.
- Install. The image leaves the database to the web installer. Here the web installer stays disabled
  (`IPAM_DISABLE_INSTALLER=true`). On the first start, when the database has no `settings` table, the package loads
  phpIPAM's own `db/SCHEMA.sql` with the database account and sets version, site title and a site URL, the same
  steps the web installer takes. Then the password of `Admin` is set to the one in the password file with phpIPAM's
  own hashing (`User::crypt_user_pass`, `$6$` SHA-512 crypt) and without the forced change of the default password.
  `SCHEMA.sql` includes phpIPAM's example sections and subnets, as the web installer does: the description says
  they can be deleted.
- Generated password. The default password policy of phpIPAM allows letters and digits only, so the generated
  password has no symbols. The description tells users about the policy for new passwords.
- Scans. The `-scan` container runs `discoveryCheck.php`, `pingCheck.php` and `resolveIPaddresses.php` every 15
  minutes (`SCAN_INTERVAL_SECONDS`), the scripts the upstream `phpipam-cron` image runs from cron as root. Ping works
  as 1000 without capabilities through unprivileged ICMP sockets (`net.ipv4.ping_group_range`, which Docker sets for
  containers by default). The same applies to the scan button in the web container.
- Uploads. The custom logo is written to `public/css/images/logo`, which is the `logo` volume. Its `.htaccess` (only
  `.png` may be served) is written again at each start, because the volume hides the image's copy. The two import
  folders (temporary CSV/XLS files) are tmpfs with a deny-all `.htaccess`.
- Password reset. If a file named `reset-admin-password` exists in the `login` folder, the next start sets the
  password of `Admin` back to the one in the file (same steps as phpIPAM's `functions/scripts/reset-admin-password.php`,
  which also turns off 2FA and passkey-only login for that account) and deletes the marker.
- Healthchecks: `wget /` for phpIPAM, a marker written after the first scan round for `-scan`.

## Results

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` | check passed (x86_64 and aarch64 packages) |
| Start-up | fresh install healthy after about 10 seconds. Log: "PlainKit: phpIPAM database installed", "PlainKit: the password of Admin was set". `id` is `uid=1000` in both containers, writing to `/etc` and `/phpipam` fails (read-only). Listening port in the container: 8080 |
| Sign-in | from the LAN IP: a wrong password shows "Invalid username or password". `Admin` with the password file opens the dashboard (screenshot 02), no forced password change. No request goes to `localhost` |
| Anonymous access | `/install/` and `/upgrade/` answer 403 (`DirectoryIndex disabled` from upstream) and `index.php` there shows the login form. The API answers 503 "API server disabled" (upstream default). The upload folders and the logo `.htaccess` answer 403. Admin pages loaded directly (`app/admin/...`) answer 403 "Administrative privileges required" or fail without output, as upstream. `/server-info`, `/server-status` and `/~apache/` go to the login page. `config.php` is outside the web root |
| Subnets and addresses | a subnet `172.19.0.0/29` added in the section Customers with Check hosts status and Discover new hosts on (screenshot 03), an address with hostname, MAC and description added (screenshot 01) |
| Scans | `discoveryCheck` in the `-scan` container: "Scan complete, 5 new hosts" (the Docker gateway and the four containers, with DNS names), `pingCheck`: "5 last_seen updates". The status dots in the address list are green. `ping` also works in the web container |
| Tools | IP calculator for `192.168.10.0/23` (screenshot 04) |
| Custom logo | uploaded in Administration > phpIPAM settings: stored as `logo/logo.png` in the app folder and served to the login page |
| Password change | changed on My account: after a restart the new password signs in and the file password is refused. A password with a `-` is refused by the default policy ("Too many symbols (maximum 0)") |
| Password reset | `login/reset-admin-password` created, restart: the log shows "PlainKit: the password of Admin was set to the one in login/admin-password.txt", the marker is deleted, the file password signs in and the changed one is refused |
| Uninstall + reinstall (data kept) | healthy again after about 10 seconds, the schema is not loaded again. Subnet, addresses, logo and password are unchanged |
| Memory | about 42 MB for phpIPAM, 7 MB for the scan container and 140 MB for MariaDB at rest. Image size: about 150 MB for `phpipam/phpipam-www` |
| Logs | container log: no errors or warnings apart from the lines caused by the anonymous access test (403s and the upstream PHP errors of admin pages loaded without a session) |
| Outbound requests | server: when an administrator uses the app, phpIPAM checks `github.com/phpipam/phpipam/releases.atom` for a new version once a week (upstream default, `vcheckDate`, described in the app description), and mail servers once mail is set up. Only when locations with addresses are used: the server looks up coordinates at `nominatim.openstreetmap.org` and the browser loads map tiles from `tile.openstreetmap.org` (upstream). Browser: none on the pages checked (login, dashboard, subnets, addresses, tools, settings, My account) |

## Notes for users and reviewers

- The description (`important`) explains the sign-in as `Admin` with the password file (which keeps only the first
  password), the password policy, the example data, turning on host checks and discovery per subnet, setting the
  Site URL for links in e-mails, the weekly version check, the password reset marker, and backing up the app folder.
- Name: the package says it is not affiliated with or endorsed by the phpIPAM project (description, `auth`), and
  uses its own icon instead of the phpIPAM logo.
- Data: `DockerAppData/plainkit-phpipam` (`db`, `logo`, `secrets`, `login`).
- License: GPL-3.0-only (`misc/gpl-3.0.txt`, README "released under the GPL v3 license", `composer.json`
  `GPL-3.0-only`).
- Icon: drawn for this package (a small network tree), 12 elements, 0.9 KB.
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues
