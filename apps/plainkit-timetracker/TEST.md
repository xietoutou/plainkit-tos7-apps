# TimeTracker 5.26.0 for TOS 7: test report

Package: `plainkit-timetracker` (x86_64 and aarch64). Images: `drytrix/timetracker:5.26.0` (the upstream project's
official multi-arch image on Docker Hub, unmodified), `postgres:16.16-alpine3.25` and `alpine:3.25.1` (Docker
official images).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directory is owned by 1000:1000, then the images are pulled, created and started. The app was opened from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Changes since 5.24.0.1 (review of 2026-12-31)

The review said "could not be opened after installation" while its report says "installed and started successfully,
29/29 checks passed". On a fresh install nothing answered on port 18113 until the database and the migrations were
done: 31 s on the test PC, minutes on a slow CPU.

| Review item | Change |
|---|---|
| Web page not reachable | The three containers start at the same time. Port 18113 answers after 1 to 3 s with a page "TimeTracker is starting" that reloads itself. It shares the listening port with gunicorn and ends when the app is loaded, so there is no moment without an answer. Fresh install on x86_64: page after 1.3 s, sign-in page after about 14 s (5.24.0.1: no answer for 31 s). aarch64 under QEMU: page after 3 s, sign-in page after 103 s, every request in between answered |
| C8 third-party APIs | Listed in the Privacy section of the README: endpoints, what is sent, when |
| S11 file permissions | `login/admin-password.txt` and `secrets/*` mode 600 in folders with mode 700. The database container now also drops all capabilities and has `no-new-privileges`. `/metrics` needs a random token (upstream shows it to everybody) |
| S6, T2 hard-coded credentials | There are none: every password and key is random and made on the first start. The database address that looked like one (`user:password@host` with the password read from a file) is now put together in the start script |
| T1 CVE | TimeTracker 5.26.0 (upstream's security fixes of 5.25.1, 5.25.2 and 5.26.0), alpine 3.25.1. What a scanner still lists is in Debian packages of upstream's image, most without a fixed version, and in `gosu` of the postgres image, which is not run here |

## Packaging notes

- Three containers, all `user: 1000:1000`; the secrets and app containers have a read-only root filesystem, all
  capabilities dropped and `no-new-privileges`:
  - `plainkit-timetracker-secrets` (alpine): on the first start writes the database password, the Flask
    `SECRET_KEY` and a Fernet key for secrets stored in the database to `secrets/` (mode 600), and a random
    administrator password to `login/admin-password.txt` (mode 600, owner 1000), then idles.
  - `plainkit-timetracker-db` (postgres): `POSTGRES_PASSWORD_FILE` from `secrets/`.
  - `plainkit-timetracker`: sets `SECRET_KEY`, `METRICS_TOKEN` and `DATABASE_URL` from the secrets files,
    `SETTINGS_ENCRYPTION_KEY_FILE` points to the Fernet key. `/tmp`, `/app/logs` and `/app/instance` are tmpfs.
    Healthcheck: `curl` on `http://127.0.0.1:8080/_health`.
- First administrator and first-run wizard. Upstream `start.py` waits for the database, runs the migrations, creates
  the user `admin` without a password and starts gunicorn. A user without a password gets whatever password is
  typed at the first sign-in, and until the wizard is finished every page redirects to `/setup`, which needs no
  sign-in (it also has a "allow self-registration" switch). On a NAS anybody on the network could do either before
  the owner. The package loads the upstream `start.py` unchanged and wraps its `ensure_default_data` step: after
  the upstream step it gives `admin` the generated password (only while `admin` has none), calls the upstream helper
  `ensure_super_admin_exists` (the Docker start path skips it, so otherwise nobody can give the Admin role to
  others) and marks the wizard finished with usage statistics off. Then the upstream `main()` continues and starts
  gunicorn. Before the fix, an unauthenticated `GET /` returned 302 to `/setup` and `/setup` returned 200; after
  it, `/` redirects to `/login` and `/setup` to `/dashboard` (then `/login`).
- `ENABLE_TELEMETRY=false`: the official image has a census URL built in; with this variable set the upstream
  `is_telemetry_enabled()` returns false whatever the Admin switch says, so no census or heartbeat is sent. The
  Sentry DSN in the official image is empty.
- `AI_ENABLED` is not set: upstream copies it into a nullable boolean settings column as the string "false", the
  insert fails and the app falls back to an in-memory settings row (log: "Returning transient in-memory Settings
  instance"). Unset, the feature is off by default and the settings row is created normally.
- HTTP on the LAN: `SESSION_COOKIE_SECURE=false`, `REMEMBER_COOKIE_SECURE=false`, `CSRF_COOKIE_SECURE=false`,
  `WTF_CSRF_SSL_STRICT=false`, `PREFERRED_URL_SCHEME=http`, the values of the upstream NAS compose file. The log
  line "SESSION_COOKIE_SECURE should be true in production" is expected for that reason.
- Memory after the tests: app about 240 MB, database about 40 MB.

## Results

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` (both architectures) | check passed |
| Start-up | all three containers healthy about 14 seconds after start (migrations included); `id` in the app container is `uid=1000 gid=1000`; writing to `/` and `/app` fails (read-only); `secrets/*` are mode 600. Log: `plainkit: password set for user admin`, `Promoted 'admin' to super_admin`, `plainkit: first-run wizard closed` |
| Sign-in | a wrong password shows "Invalid username or password"; an unknown name shows "User not found" (self-registration off); `admin` with the password from `login/admin-password.txt` opens the dashboard (screenshot 01 is the sign-in page) |
| Client, project, time | created client "Riverside Bakery" and project "Website redesign", logged 2.5 h on it with Log Time (screenshot 03); the project page lists the hours (screenshot 04) and Reports shows the totals (screenshot 02) |
| Second user | Admin > Users > Create User "mali" with a default password (screenshot 05). With the role User, mali sees only projects she created (upstream rule `view_own_projects_only`), so she was given the role Manager; she then logged 2.25 h on the admin's project. `/admin` and `/admin/settings` return 403 for her, `/admin/users` is readable for Manager (upstream permission) |
| Roles | after the fix the role list for the administrator includes Admin and Super_admin |
| Uninstall + reinstall (data kept) | admin signs in with the same password; both users and entries are still there (project shows admin 2.50 h, mali 2.25 h); mali's browser session is still valid (same `SECRET_KEY`); nothing is re-created (no `plainkit:` lines in the log) |
| Update from 5.24.0.1 | data made with 5.24.0 (client, project, 2.5 h logged) is there after the update, the same password signs in, About shows v5.26.0 |
| Stop and start | `docker stop` 2.2 s (exit 0), during the setup 0.5 s (exit 0). `docker kill` then start: app back after about 10 s, no restarts |
| Secrets | database password, session key, metrics token and admin password are not in `docker inspect` or the logs. `/metrics` without the token: 401 |
| Outbound connections | none from the app during a 45 s watch after a start |
| aarch64 | the arm64 images of the same tags run under QEMU (`uname -m` aarch64): healthy, sign-in works |
| Outbound requests | Admin pages call `/api/version/check`, which asks GitHub for the latest release. Integrations (calendars, Slack, accounting, e-invoicing) only contact their services when configured. Listed in the description. |

## Notes for users and reviewers

- The description (`important`) explains:
  - where the first password is (`login/admin-password.txt`) and that it can be changed at `/change-password`;
  - that the wizard is skipped, so time zone, currency and company details are in Admin > Settings and areas can be
    turned off in Admin > Modules;
  - to always set a password when creating a user (an account without one is taken by whoever signs in first), and
    that team members who log time on someone else's projects need the role Manager;
  - usage statistics off, the GitHub version check, integrations;
  - plain http on the LAN, and VPN or HTTPS reverse proxy for internet access.
- Data: `DockerAppData/plainkit-timetracker` (`db`, `data`, `logos`, `secrets`, `login`).
- License: GPL-3.0. The icon is the upstream `app/static/images/timetracker-logo-icon.svg`, unchanged
  (12 elements, about 1 KB).
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues
