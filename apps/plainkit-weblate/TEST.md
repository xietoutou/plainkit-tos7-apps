# Weblate 2026.12.1 for TOS 7: test report

Package: `plainkit-weblate` (x86_64 and aarch64). Images: `weblate/weblate:2026.12.1.0` (the upstream project's
official multi-arch image on Docker Hub, unmodified), `postgres:16.16-alpine3.25`, `redis:8.12.2` and
`alpine:3.25.0` (Docker official images).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directory is owned by 1000:1000, then the images are pulled, created and started. The app was opened from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- Four containers, all `user: 1000:1000`:
  - `plainkit-weblate-secrets` (alpine, read-only, all capabilities dropped): on the first start writes random
    database and Redis passwords to `secrets/` (mode 600), a random password for the `admin` user to
    `login/admin-password.txt` (mode 644, readable with File Manager) and a commented `config/weblate.env`, then idles.
  - `plainkit-weblate-db` (PostgreSQL 16, `POSTGRES_PASSWORD_FILE`) and `plainkit-weblate-redis` (password from the
    file, append-only file in `redis/`).
  - `plainkit-weblate`: read-only root filesystem, all capabilities dropped, `no-new-privileges`, tmpfs on `/tmp`
    and `/run`. It runs the upstream entrypoint `/app/bin/start runserver` unchanged, which already reads
    `POSTGRES_PASSWORD_FILE`, `REDIS_PASSWORD_FILE` and `WEBLATE_ADMIN_PASSWORD_FILE`. A short `sh` wrapper before it:
    1. reads `config/weblate.env`, exporting only a fixed list of keys (site address, outgoing e-mail, open sign-up,
       require sign-in, avatars), with spaces and CR trimmed and empty values skipped;
    2. uses `localhost:18111` as the site address when none is set (upstream refuses to start without one);
    3. passes the admin password file only until the first successful start (marker `data/.plainkit-admin-set`,
       written once `/healthz/` answers). Upstream re-applies `WEBLATE_ADMIN_PASSWORD` at every start, which would
       undo a password the user changed in the app.
- `group_add: 0`: the upstream image runs uid 1000 with the supplementary group 0, which owns `/var/log/nginx`
  (links to stdout/stderr). With only `1000:1000` nginx cannot open its log and the container restarts. The root
  filesystem is read-only, so the group gives no write access to anything else.
- `WEBLATE_ENABLE_HTTPS=0` (no Secure cookies on `http://NAS-IP:18111`), `WEBLATE_REGISTRATION_OPEN=0` (invite
  only), `WEBLATE_IP_PROXY_HEADER=HTTP_X_FORWARDED_FOR` (the bundled nginx overwrites that header with the real
  client address, without it every request logs "could not obtain remote IP address").
- Memory: upstream sizes its workers from the CPU count, which used 2.4 GB on the 16-core test host. The package sets
  `WEBLATE_WORKERS=2` and `CELERY_COMBINED_OPTIONS=--concurrency 2`, measured about 1.1 GB for the app container
  (PostgreSQL about 50 MB, Redis about 10 MB).

## Results

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` (both architectures) | check passed |
| Start-up | all four containers healthy 55 seconds after the first start (migrations), about 30 seconds on later starts; `id` in the app container is `uid=1000 gid=1000 groups=1000,0`; writing to `/` or `/etc` fails (read-only); all data files are owned by 1000 |
| Sign-in | `admin` with the password from `login/admin-password.txt` signs in (screenshot 03); a wrong password shows "Please enter the correct username and password." |
| Project and component | created a project, then a component with "Translate document" from an uploaded English JSON file (8 strings); added Thai |
| Translating | translated four strings in the editor (screenshot 01); the language overview shows the progress (screenshot 02); the downloaded `th.json` contains them |
| Open sign-up | `/accounts/register/` says "new registrations are turned off" |
| Site address | with `WEBLATE_SITE_DOMAIN= 172.21.78.227:18111 \r` in `config/weblate.env` and a restart, the invitation link and the links in e-mails use that address (the default is `http://localhost:18111/...`) |
| E-mail, invitation, second user | test only: a Mailpit container on the app network as SMTP server, set in `config/weblate.env`. Manage > Users > Add new user sent the invitation; "Mali" registered through it, got the confirmation e-mail, accepted, set a password through the e-mailed reset link, signed in and translated a string that the admin then saw in the download. Screenshot 04 shows both users. Without a mail server the invitation is stored but the e-mail fails (logged), so the description says other users need SMTP |
| Require sign-in, avatars | `WEBLATE_REQUIRE_LOGIN=1` makes anonymous visits redirect to the sign-in page; `WEBLATE_ENABLE_AVATARS=0` reaches the app; both back to the defaults afterwards |
| Admin password not reset | after the first start the log no longer shows "Updating admin user password" on restarts |
| Uninstall + reinstall (data kept) | healthy again after 35 seconds; admin and Mali sign in with their passwords; project, component and all five Thai strings are still there; no restarts |
| Outbound requests | with the defaults the server downloads profile pictures from `www.gravatar.com` (upstream default, `WEBLATE_ENABLE_AVATARS=0` turns it off) and fetches `https://pypi.org/pypi/weblate/json` for its "new version available" check (cached for a day). Everything else (Git remotes, machine translation, SMTP) only happens when the user sets it up. Listed in the description. |

## Notes for users and reviewers

- The description (`important`) explains:
  - signing in with `admin` and the password from `login/admin-password.txt`, which is only used on the first start;
  - that the first start takes about a minute and Weblate needs about 1.2 GB of memory;
  - setting the site address in `config/weblate.env`, and why;
  - that inviting translators needs outgoing e-mail, set in the same file, and that open sign-up is off;
  - that public projects can be browsed without signing in, and how to change that;
  - the outbound requests above;
  - plain http on the LAN, and VPN or HTTPS reverse proxy for internet access.
- Data: `DockerAppData/plainkit-weblate` (`data`, `cache`, `db`, `redis`, `config`, `login`, `secrets`).
- License: GPL-3.0-or-later. The icon is the upstream Weblate logo (`weblate/static/weblate.svg`), unchanged
  (16 elements, 3.4 KB).
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## Package revision 2026.12.1.2

Redis is started with `--ignore-warnings ARM64-COW-BUG`. On arm64 it tests the kernel for an old copy-on-write
bug at start and exits when the test fails, which stops the app (seen in the aarch64 review of another
PlainKit package). Test with the Redis image as uid 1000, read-only, under QEMU for arm64: without the option it
exits with code 1 at start, with it it runs and accepts connections. On amd64 the option changes nothing.
Nothing else in the package changed.
