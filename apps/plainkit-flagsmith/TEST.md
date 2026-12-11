# Flagsmith 2.299.0 for TOS 7: test report

Package: `plainkit-flagsmith` (x86_64 and aarch64). Images: `flagsmith/flagsmith:2.299.0` (the upstream project's
official multi-arch image on Docker Hub, unmodified), `postgres:16.16-alpine3.25` and `alpine:3.25.0` (Docker
official images).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directory is owned by 1000:1000, then the images are pulled, created and started. The site was opened
from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- Three containers, all `user: 1000:1000` with `no-new-privileges`:
  - `plainkit-flagsmith-secrets` (alpine): on the first start writes the database password and the Django keys to
    `secrets/` (umask 077) and a random initial admin password to `login/admin-password.txt` (mode 644, readable
    with File Manager), then idles.
  - `plainkit-flagsmith-db` (PostgreSQL 16): password from `POSTGRES_PASSWORD_FILE`, healthcheck `pg_isready`.
  - `plainkit-flagsmith` (API and dashboard in one image): the start command reads the secrets, runs
    `flagsmith migrate`, creates the admin user once if there is no user yet, and then runs `flagsmith serve`.
    Healthcheck: `flagsmith healthcheck tcp` (upstream's own command).
- Admin account: upstream has no default account. Its documented first-run step is an `/api/v1/users/config/init/`
  page that lets whoever opens it first create the admin, which is risky on a shared network, so this package
  creates `admin@flagsmith.local` with the generated password instead and sets `ALLOW_ADMIN_INITIATION_VIA_URL=false`.
- Sign-up: `ALLOW_REGISTRATION_WITHOUT_INVITE=false`. Only people with an invite link can create an account.
- Dashboard's own flags: the dashboard asks a Flagsmith instance for its own UI settings. By default it calls
  Flagsmith's cloud (`edge.api.flagsmith.com`) with the user's email address. Upstream documents a
  "Flagsmith on Flagsmith" setup instead: the start command creates, once, a small internal organisation
  "Dashboard settings (Flagsmith on Flagsmith)" with one environment whose key is `plainkit-local-only`, and
  `FLAGSMITH_ON_FLAGSMITH_API_URL=/api/v1/` points the dashboard at this installation. The admin is not a member of
  that organisation, so it does not appear in the dashboard. `ENABLE_TELEMETRY=false`.
- `USE_SECURE_COOKIES=false`, `COOKIE_SAME_SITE=lax`: without them the session cookie is marked secure and a page
  reload over plain http logs the user out (seen in testing). The description recommends a VPN or an HTTPS
  reverse proxy for internet access.
- `PROMETHEUS_MULTIPROC_DIR` lives in the container's `/tmp` (created at start).
- Memory after the tests: about 310 MB for the app and 50 MB for PostgreSQL.

## Results

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` (both architectures) | check passed |
| Start-up | all three containers healthy; database migration takes about 70 seconds on the first start; `id -u` is 1000 in every container and all data files are owned by 1000 |
| First sign-in | `admin@flagsmith.local` with the password from `login/admin-password.txt` (screenshot 01); created the organisation "Home Lab" in the dashboard (screenshot 02); a page reload keeps the session |
| Sign-up closed | `POST /api/v1/auth/users/` without an invite returns 403; with an invite link from the organisation: sign-up 201, sign-in 200, joining the organisation 200, and the new member sees only "Home Lab" |
| Flags | created project "Home Automation", environment Production and feature `night_mode` with value `22:00`; an SDK-style request `GET /api/v1/flags/` with the environment key returns `night_mode` enabled with `"22:00"` |
| Outbound requests | the dashboard no longer calls Flagsmith's cloud; what is left is the GitHub star counter in the header and some images in the getting-started page |
| Uninstall + reinstall (data kept) | the admin signs in with the same password; organisation, project, environment and the `night_mode` flag are unchanged (screenshot 03); the SDK request still returns the flag; no duplicate admin or internal organisation after restarts |

## Notes for users and reviewers

- The description (`important`) explains:
  - signing in with `admin@flagsmith.local` and the password in `login/admin-password.txt`, and changing it in the
    account settings;
  - that open sign-up is off and how to add people (invite links; email invites need SMTP, not set up here);
  - that apps and SDKs must reach `http://NAS-IP:18105/api/v1/` with the environment key from SDK Keys;
  - plain http on the LAN, and VPN or HTTPS reverse proxy for internet access;
  - telemetry off and the internal project the dashboard reads its own settings from;
  - the first start taking about a minute.
- Data: `DockerAppData/plainkit-flagsmith` (`db`, `secrets`, `login`).
- License: BSD-3-Clause. The icon is the unmodified upstream Flagsmith logo (`docs/static/img/logo.svg`).
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues
