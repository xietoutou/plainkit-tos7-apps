# LibreBooking 8.0.0 for TOS 7: test report

Package: `plainkit-librebooking` (x86_64 and aarch64). Images: `librebooking/librebooking:8.0.0-3.7.0` (the
upstream project's official multi-arch image on Docker Hub, unmodified) and `mariadb:11.8.10-noble` (Docker
official image).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directory is owned by 1000:1000, then the images are pulled, created and started. The app was opened from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- Three containers, all `user: 1000:1000`; the init and app containers have a read-only root filesystem, all
  capabilities dropped and `no-new-privileges`:
  - `plainkit-librebooking-init` (the LibreBooking image with a shell command): on the first start writes the
    database passwords to `secrets/` (mode 600) and a random administrator password to
    `login/admin-password.txt` (mode 644, readable with File Manager). On every start it copies the program files
    of the image's `config/` folder (`config.dist.php`, `timezones.php`, ...) to the `config` volume, so an update
    brings the new ones. `config.php` is created once from `config.dist.php` and then belongs to the
    administrator (Application Configuration rewrites it); it is mode 600 because it can hold the SMTP password.
    It also creates `uploads/images`, `uploads/reservation` and `uploads/tos`. Then it idles.
  - `plainkit-librebooking-db` (mariadb): `MARIADB_PASSWORD_FILE` / `MARIADB_ROOT_PASSWORD_FILE` from `secrets/`.
  - `plainkit-librebooking`: Apache + PHP on port 8080 as uid 1000. `/tmp`, `/var/run/apache2`,
    `/var/lock/apache2`, `/var/www/html/tpl_c` (template cache) and `/config` (declared as a volume by the image,
    unused here) are tmpfs. Database host, name and user come from `LB_DATABASE_*` variables, the password is read
    from `secrets/`. The upstream cron container is replaced by `supercronic` (shipped in the image) running the
    upstream job list (auto-release, missed check-in, reminders, series end, waiting list, session clean-up) in
    the background. Healthcheck: `curl` on `http://127.0.0.1:8080/Web/index.php`.
- Database and first administrator. Upstream expects the `/Web/install` page with an install password typed by the
  owner, and then makes the first account that registers itself an administrator. On a NAS anybody on the network
  could register first. The package leaves the install password empty (the install page stays disabled: "set the
  install password before the installation can be run") and runs a small PHP script before Apache starts, using
  the upstream classes unchanged: `Installer::GetVersion()`; on an empty database `Installer::InstallFresh()`
  (schema, upgrades, initial data, same as the install page), otherwise `Installer::Upgrade()` (applies only newer
  upgrade scripts, so a later image updates the schema). When there is no user, `Registration::Register()` creates
  `admin` with the generated password and `SetAdminFirstRegistrationStrategy::HandleLogin()` puts it in the group
  Administrators, as upstream does at the first sign-in. A failing step stops the container instead of starting a
  half-installed app.
- `config.php` changes from `config.dist.php` (shown by `diff`):
  - `script.url` = `/Web`: upstream needs it (cookie path, redirects, image URLs) and its examples use a fixed host
    such as `http://localhost:8080/Web`. With the path only, every link stays relative to the address the user
    typed, so the NAS IP and any host name both work. Only links in emails would lack the host, and email is off
    by default (below).
  - `allow.self.registration` = false (upstream default true).
  - `privacy.view.schedules` = false: upstream lets visitors who are not signed in see schedules and calendars.
  - `email.enabled` = false: without a mail server every booking logged "SMTP Error: Could not connect to SMTP
    host". The description says where to set SMTP and switch it on.
  - `default.timezone` = UTC (upstream Europe/London), `logging.folder` = `/tmp/librebooking-log` (its `app.log`
    is followed into the container log, like the upstream entrypoint does).
- Browser assets: `use.local.js.libs` is true upstream, so jQuery, Bootstrap and the other libraries come from the
  image. While browsing dashboard, schedule, reservation, calendar and the admin pages, the browser made no request
  to another host.
- Image size 1.32 GB (upstream). Memory after the tests: app about 72 MB, database about 130 MB, init about 1 MB.

## Results

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` (both architectures) | check passed |
| Start-up | all containers healthy about 10 seconds after the database; `id` in the app container is `uid=1000 gid=1000`; writing to `/var/www/html` and `/etc` fails (read-only); `secrets/*` and `config/config.php` are mode 600. Log: `plainkit: creating the database tables`, `plainkit: created the account admin`, `plainkit: admin is in the group Administrators`. Only port 8080 listens |
| Exposed files | `/config/config.php` and `/database_schema/create-schema.sql` return 403 (upstream `.htaccess`); `/Web/register.php` redirects to the sign-in page; `/Web/install/` shows that no install password is set |
| Sign-in | a wrong password shows "We could not match your username or password"; `admin` with the password from `login/admin-password.txt` opens the dashboard with Application Management and Configuration (screenshot 01 is the sign-in page) |
| Resource | Application Management > Resources > Add Resource "Meeting Room A", permission granted automatically, with an image; the image is stored in `uploads/images` and served with 200 (screenshot 04) |
| Second user | Application Management > Users > Add User "mali" with a password (screenshot 05); she signs in and sees the room on her dashboard. As her, the admin pages answer 302 to the sign-in page and contain no admin data. (Upstream then sends a signed-in user back to the page she asked for, so a browser that follows the redirects stops with "too many redirects"; this is upstream behaviour and not caused by the package.) |
| Booking | mali books Meeting Room A on 2026-12-15 10:00-11:30 ("Your reservation was successfully created", screenshot 03); it shows on the schedule (screenshot 02) and in the database. The admin then tries 11:00-12:00 in the same room and gets "There are conflicting reservations"; nothing is stored |
| Visitors | without signing in, `/Web/schedule.php`, `/Web/view-schedule.php` and `/Web/view-calendar.php` redirect to the sign-in page; `/Web/view_resources.php` lists no resource |
| Uninstall + reinstall (data kept) | healthy again after 10 seconds; the reservation, both users and the resource image are still there; admin and mali sign in with the same passwords; nothing is re-created (no `plainkit:` lines in the log). PHP sessions live in `/tmp`, so everyone signs in again after a restart (said in the description) |
| Outbound requests | none by default. Sign-in with Microsoft, Google, OAuth, Keycloak and paid credits with PayPal contact those services only when configured. Listed in the description. |

## Notes for users and reviewers

- The description (`important`) explains:
  - where the first password is (`login/admin-password.txt`) and that it can be changed under My Account > Change
    Password;
  - that self-registration is off, how to add people and resources (with "Permission is automatically granted");
  - how to switch email on (gear icon > Application Configuration, phpmailer SMTP settings), the UTC time zone,
    the private schedules and signing in again after a restart;
  - the optional integrations, plain http on the LAN, and VPN or HTTPS reverse proxy for internet access.
- Data: `DockerAppData/plainkit-librebooking` (`db`, `config`, `uploads`, `secrets`, `login`).
- License: GPL-3.0. The icon is the upstream `Web/favicon.svg`, unchanged (17 elements, about 3 KB).
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues
