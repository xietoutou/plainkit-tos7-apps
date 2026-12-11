# Tolgee 3.256.5 for TOS 7: test report

Package: `plainkit-tolgee` (x86_64 and aarch64). Images: `tolgee/tolgee:v3.256.5` (the upstream project's official
multi-arch image on Docker Hub, unmodified), `postgres:16.16-alpine3.25` and `alpine:3.25.0` (Docker official
images).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directory is owned by 1000:1000, then the images are pulled, created and started. The site was opened
from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- Three containers, all `user: 1000:1000`:
  - `plainkit-tolgee-secrets` (alpine, read-only, all capabilities dropped): on the first start writes the database
    password and the sign-in token key to `secrets/` (umask 077) and a random initial admin password to
    `login/admin-password.txt` (mode 644, readable with File Manager), then idles.
  - `plainkit-tolgee-db` (PostgreSQL 16): password from `POSTGRES_PASSWORD_FILE`, healthcheck `pg_isready`.
  - `plainkit-tolgee`: a one-line wrapper exports `SPRING_DATASOURCE_PASSWORD`, `TOLGEE_AUTHENTICATION_JWT_SECRET`
    and `TOLGEE_AUTHENTICATION_INITIAL_PASSWORD` from those files and then runs the image's own `/app/cmd.sh`.
    Healthcheck: `wget --spider http://127.0.0.1:8080/actuator/health` (as the image's own healthcheck).
- The upstream image is a PostgreSQL image with Tolgee added, and by default starts its own embedded PostgreSQL.
  This package turns that off (`TOLGEE_POSTGRES_AUTOSTART_ENABLED=false`) and uses a separate PostgreSQL container,
  as upstream's own compose template (`docker/docker-compose.template.yml`) does.
- Sign-in: upstream's Docker profile turns authentication off (everyone is logged in as admin). This package sets
  `TOLGEE_AUTHENTICATION_ENABLED=true`. The initial user is `admin` with the generated password. Upstream only
  applies the initial password until the user changes it in the web UI (checked, see below).
- `TOLGEE_AUTHENTICATION_REGISTRATIONS_ALLOWED=false` (upstream default, set explicitly): only people with an
  invitation can create an account. `TOLGEE_TELEMETRY_ENABLED=false`.
- `/data` (the image's `VOLUME`) holds uploaded screenshots and avatars and is bound to `data/`.
- Memory after the tests: about 1.6 GB for Tolgee on a 20 GB test host (the JVM sizes its heap from the host's
  memory) and 70 MB for PostgreSQL. The description asks for about 1.5 GB of free memory.

## Results

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` (both architectures) | check passed |
| Start-up | all three containers healthy after about 70 seconds on the first start (database migration); `id` in the app container is `uid=1000 gid=1000`; all data files are owned by 1000 |
| Sign-in | `admin` with the password from `login/admin-password.txt` works in the web UI (screenshot 01, the project list in screenshot 02); a wrong password returns 401; API calls without a token return 401 |
| Sign-up closed | `POST /api/public/sign_up` without an invitation returns 401 `registrations_not_allowed` |
| Translation work | created project "Home Lab App" with English, Chinese and Thai and three keys (one with an ICU placeholder) through the API; typed the missing Thai translation in the web editor and saved it |
| Invitations | a project invitation of type Translate limited to Thai: sign-up with the invitation code 200; the translator sees only that project, can edit Thai (200) and is refused for Chinese (403) |
| Export | `GET /v2/projects/{id}/export?format=JSON` returns the Chinese and Thai files with all three keys |
| Outbound requests | none seen from the browser during sign-in, the project list and the translation editor |
| Uninstall + reinstall (data kept) | project, keys and all translations, including the ones edited in the UI and by the translator, are unchanged (screenshot 03); exports are identical; the translator can still sign in |
| Changed admin password | after changing the admin password in the UI and restarting, the new password works and the file password is refused (401), so the start-up setting does not reset a changed password |

## Notes for users and reviewers

- The description (`important`) explains:
  - signing in with `admin` (typed in the Email box) and the password in `login/admin-password.txt`, and that the
    file is no longer used after the password is changed;
  - that open sign-up is off and how to add people (invitation links on a project's Members page; email invites
    need SMTP, not set up here), with per-language rights for translators;
  - that machine translation services are not set up;
  - plain http on the LAN, and VPN or HTTPS reverse proxy for internet access;
  - telemetry off, the first start taking about a minute, and the memory need.
- Data: `DockerAppData/plainkit-tolgee` (`db`, `data`, `secrets`, `login`).
- License: Apache-2.0 for the platform. Code in the upstream `ee/` folders has its own license and is only active
  with a Tolgee license key, which this package does not set.
- Icon: the upstream favicon (`webapp/public/favicon.svg`), unchanged except for its width and height attributes
  (35 to 256) so it renders at icon size.
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues
