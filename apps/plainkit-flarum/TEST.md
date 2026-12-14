# Flarum 2.0.2 for TOS 7: test report

Package: `plainkit-flarum` (x86_64 and aarch64: `crazymax/flarum:2.0.2`, the Flarum image maintained by CrazyMax
on Docker Hub for amd64, arm64 and arm/v7, plus `mariadb:11.8.10-noble`). Both images are used unmodified
(Flarum: MIT, docker-flarum: MIT, MariaDB: GPL-2.0).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directories are owned by 1000:1000, then the images are pulled, created and started. The forum was
opened from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- Three services, all `user: 1000:1000`, all capabilities dropped, `no-new-privileges`:
  - `plainkit-flarum-secrets` (the Flarum image, read-only root filesystem) creates the two database passwords
    in `secrets/` (mode 600) and `login/admin-password.txt` (mode 644, readable with File Manager: user `admin`,
    e-mail `admin@example.com`, random password) on the first start, then idles.
  - `plainkit-flarum-db` (MariaDB, utf8mb4) with its data in `db/`.
  - `plainkit-flarum` (the image's own user `flarum` is uid 1000 and owns the program folder `/opt/flarum`).
- The image's start script is not used: it runs s6 as root and installs Flarum with the administrator `flarum`
  and the public password `flarum`. The package's start script does what the image does, as uid 1000:
  - links `public/assets` and `storage` to the `data` folder (`data/assets`, `data/storage`), as the image does,
  - writes `config.php` on every start: the database password is read from `/secrets/db_password` at runtime
    (not written into the file), and the forum address (`url`) follows the `Host` of the request, checked against
    a host[:port] pattern, unless `data/base-url.txt` holds a fixed address. Flarum's compiled CSS uses relative
    font URLs, so the forum works from `localhost` and from the LAN IP at the same time (tested),
  - first start: `php flarum install` with the administrator from the login file (the YAML with the passwords is
    written to tmpfs with mode 600 and deleted), `mail_driver: log` so that sign-ups do not fail before an SMTP
    server is entered, forum title "My Forum",
  - installs the extensions listed in `data/extensions/list` with Composer (the image's own mechanism, cache in
    `data/extensions/.cache`) and removes the ones taken off the list,
  - also installs `flarum/mentions` 2.0.3 and `flarum/realtime` 2.0.3: the image bundles 2.0.2, which is affected
    by the advisories "Stored XSS in flarum/mentions when selecting text in a post" and the two realtime advisories
    of 2026-11-28 (fixed in 2.0.3). There is no newer image tag yet. If there is no internet access the start
    continues with 2.0.2 and tries again on the next start,
  - `php flarum migrate` and `cache:clear` (with `memory_limit=512M`: the CLI compiles the CSS of every language
    and ran out of PHP's default 128 MB once a language pack was installed),
  - runs nginx and PHP-FPM from configuration written to `/tmp` (the image's templates, port 8080 instead of
    8000, PID and temp files in `/tmp`, PHP `memory_limit` 512M, uploads 16 MB) and Flarum's scheduler every 60 s
    (the admin dashboard shows "Scheduler: Active"). If nginx or PHP-FPM stops, the container exits and Docker
    restarts it.
- Reset: an empty file `login/reset-admin-password` sets the password of the user named in the login file back to
  the file's password on the next start (bcrypt, as Flarum stores it), confirms its e-mail, adds it to the Admin
  group, lifts a suspension, deletes its access tokens (all sign-ins, "remember me" and API tokens) and password
  reset tokens, and is then removed. A user name without an account is created as an administrator (if the
  e-mail is taken, `<name>@example.com` is used). A failed reset is logged and Flarum still starts.
- Health check: `wget http://127.0.0.1:8080/api` (Flarum's API root, also checks PHP and the database).
- No anonymous volumes: the image declares `/data` as a volume, it is mounted in the app and a tmpfs in the
  secrets service.

## Results

| Test | Result |
|---|---|
| Fresh install, both arches' compose valid (`build.py`, `check.sh`) | PASS |
| Healthy after first start (including the Composer security updates) | PASS, 15 s |
| Runs as uid 1000 (`id`: uid=1000(flarum)) | PASS |
| Log in from the LAN IP with the user name and password from the login file | PASS |
| Wrong password refused | PASS (401) |
| Asset and link URLs follow the address in the browser (LAN IP and localhost) | PASS |
| Fixed address in `data/base-url.txt` used for links, removed again: back to the browser address | PASS |
| Start a discussion with Markdown and a tag, reply | PASS |
| Member sign-up, confirmation e-mail written to the log with the LAN address | PASS |
| Unconfirmed member cannot post, admin activates (Controls, Edit, Activate User), member posts | PASS |
| Avatar upload (stored in `data/assets/avatars`, served 200 image/webp) | PASS |
| Tags created, ordered, used by a member | PASS |
| Extension from `data/extensions/list` (`flarum-lang/chinese-simplified` 2.0.6) installed on restart, enabled in the admin, forum shown in Chinese | PASS |
| Same extension reinstalled from the list after uninstall/reinstall (new container) | PASS |
| Extension removed from the list: `composer remove` on restart, forum still 200 | PASS |
| `flarum/mentions` and `flarum/realtime` upgraded to 2.0.3 on first start, `composer audit` no longer lists Flarum advisories | PASS |
| Reset: password changed in the database and account suspended, reset marker: file password works, suspension lifted, marker removed | PASS |
| Reset signs out: a token valid before (`/api/notifications` 200) returns 401 after | PASS |
| Reset with a user name without account (`boss`, e-mail already taken): admin `boss@example.com` created in the Admin group, can log in and list users | PASS |
| Uninstall keeping data, reinstall: healthy, discussions and users kept | PASS, 10 s |
| No anonymous volumes | PASS (0) |
| External requests from the browser | none (fonts and scripts are local) |
| Memory | app ~72 MB, MariaDB ~140 MB, secrets <1 MB |

## Notes for reviewers

- The admin dashboard loads Flarum's announcements from `discuss.flarum.org/api/discussions` (server side); they
  can be hidden on the dashboard. No other outgoing connections were seen, except Composer (packagist.org and
  GitHub downloads) when installing extensions or the security updates.
- E-mail: Flarum is installed with the `log` mail driver, so nothing is sent until the admin enters an SMTP server
  under Administration, Email. The description tells users how to activate members without e-mail.
- `composer audit` still lists advisories in libraries bundled by the image (Symfony, Guzzle, Laminas, Carbon,
  CommonMark). They need a new upstream image; the package does not replace the image's libraries.
