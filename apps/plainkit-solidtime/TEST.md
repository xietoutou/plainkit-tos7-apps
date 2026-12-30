# solidtime 0.24.0 for TOS 7: test report

Package: `plainkit-solidtime` (x86_64 and aarch64: `solidtime/solidtime:0.24.0`, `postgres:18.7-alpine3.25` and
`busybox:1.37.0-musl` are published for both on Docker Hub). The application image is the official solidtime image,
unmodified.

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directory is owned by 1000:1000, then the images are pulled, created and started. The app was opened from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- Three containers: `-secrets` (BusyBox, writes a random database password, the Laravel application key and the
  first password of the account `admin@solidtime.local`, owner-only, plus `login/admin-password.txt`, mode 600 in a
  700 folder, and makes `storage/app/public` as uid 1000 before the next container starts: that container binds the
  folder on its own, and Docker creates a bind source that does not exist yet as root), `-db` (PostgreSQL 18) and solidtime. All run as `user: 1000:1000` with
  `no-new-privileges`. `-secrets` also has a read-only root filesystem and all capabilities dropped. Only solidtime publishes a port (8000 as 18129).
- One solidtime container runs the three processes the upstream example spreads over three containers: the web
  server (Laravel Octane on FrankenPHP, 4 workers, recycled after 500 requests), the queue worker (organization
  exports, imports, mails) and the scheduler (supercronic). They run under supervisord with a configuration written
  to `/tmp` (pid file and control socket in `/tmp`, logs to the container output).
- Why the app container is not read-only: Octane copies its FrankenPHP worker script into `public/` on every start.
  `bootstrap/cache` is a tmpfs (rebuilt by `artisan optimize` on each start), `storage` is a volume, and
  `storage/app/public` is also mounted read-only at `public/storage` instead of the `storage:link` symlink.
- Why solidtime keeps Docker's default capability set: the FrankenPHP binary in the image carries the file
  capability `cap_net_bind_service`, and with all capabilities dropped the kernel refuses to run it ("Operation not
  permitted"). The process runs as uid 1000, so its effective and permitted sets are empty (`CapEff: 0` in
  `/proc/1/status`). It only listens on 8000.
- Start script: reads the database password and application key from the secrets folder, creates the API signing keys
  once with `artisan passport:keys` (stored in `storage`), runs `artisan migrate --isolated --force`,
  `optimize:clear` and `optimize`. On the first start it creates the account with `artisan admin:user:create Admin
  admin@solidtime.local --verify-email`, then sets the password from the secrets folder with Laravel's `Hash` (a
  small PHP script that boots the app). The account is also listed in `SUPER_ADMINS`, so it opens the admin panel.
- Address: `APP_URL` is left empty on purpose. Upstream's `TrustHosts` middleware then trusts every host name and URLs
  are built from the request, so the app works on any NAS address. Public file URLs become `/storage/...`.
  `APP_FORCE_HTTPS=false` and `SESSION_SECURE_COOKIE=false`, so the session cookie works over plain HTTP.
- Sign-up is off (`APP_ENABLE_REGISTRATION=false`, which upstream reads as off). Mail goes to the log
  (`MAIL_MAILER=log`). Telemetry and the update check are off (`SCHEDULING_TASK_SELF_HOSTING_TELEMETRY=false`,
  `SCHEDULING_TASK_SELF_HOSTING_CHECK_FOR_UPDATE=false`). Heartbeat URLs are not set, so `heartbeat:send` does nothing.
- Password reset. If a file named `reset-admin-password` exists in the `login` folder, the start script sets the
  password of `admin@solidtime.local` back to the one in the file, clears its two-factor secret, recovery codes and
  confirmation, deletes its sessions, then deletes the marker. It runs after the migrations, so the database is up.
  If the database is not reachable yet, the script fails and Docker restarts the container until it is.
- Healthchecks: `curl /health-check/up` for solidtime, `pg_isready` for PostgreSQL, the secret files for `-secrets`.

## Results

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` | check passed (x86_64 and aarch64 packages) |
| Install with only the first-level data folders present, as the App Center installer leaves them (package 0.24.0.2) | 0.24.0.1 started but `storage/app` and `storage/app/public` were made by Docker as root (not writable for uploads). 0.24.0.2: all three containers healthy, both folders owned by 1000 and writable from the app, `login/admin-password.txt` 600 in a 700 folder, sign-in 302 to `/dashboard` (200), healthy again after down/up |
| Start-up | fresh install healthy after about 15 seconds: migrations run, "password set for admin@solidtime.local", supervisord starts octane, worker and scheduler. `id` is `uid=1000` |
| Sign-in | from the LAN IP: `admin@solidtime.local` with the password file opens the dashboard. A wrong password is refused. Session and XSRF cookies have no `Secure` flag, `window.isSecureContext` is false and nothing in the app needs it |
| Anonymous access | `/api/v1/users/me` answers 401 without a session. `/register` shows the form, but registration is refused by upstream ("Registration is disabled") |
| Work | 3 clients, 5 projects with billable rates, 4 tasks, 4 tags and 49 time entries over three weeks plus a running timer, created through the app's own API from a signed-in browser. Dashboard, time list, calendar and reporting show them (screenshots 01 to 04) |
| Users without mail | in the admin panel, Users > Create with a password and "Email Verified?" turned on: the new user signs in and reaches the dashboard. Without the toggle the user is stopped at "verify your email address" (no mail is sent), setting "Email Verified At" on the user's edit page fixes it. The description tells users to turn the toggle on |
| Team without mail | a second user (created with `artisan admin:user:create --verify-email`) added to the organization as Employee through the admin panel (Organizations > Edit > Users > Add user). She signs in and tracks her own time (201). Listing all time entries, members, clients and the organization settings, creating clients, changing the organization and starting an organization export are refused (403). Before she was added, every request to the organization answered 403 and `/admin` answered 403 |
| Exports | organization export through the queue worker: "completed" within 5 seconds, download available. Time entry export to Excel (xlsx) and ODS returns a signed download link. CSV works (downloaded and checked) as long as no running timer is in the range: with a running timer upstream's CSV exporter fails with "Call to a member function timezone() on null" (upstream issue in 0.24.0). PDF answers "PDF renderer is not configured" (needs a Gotenberg server, not included, said in the description) |
| Password change | through the profile API with the current password: 200, the new one signs in |
| Password reset | two-factor fields set for admin in the database, then `login/reset-admin-password` created and all containers restarted at once: healthy after about 10 seconds, the marker is deleted, the file password signs in, the changed one is refused, the two-factor secret, recovery codes and confirmation are cleared |
| Uninstall + reinstall (data kept) | healthy again, 49 time entries and 2 users unchanged, the account is not created again, the API keys in `storage` are reused |
| Memory | about 450 MB for solidtime at rest (Octane with 4 workers, queue worker, scheduler), about 30 MB for PostgreSQL. Image size: about 1.28 GB for `solidtime/solidtime` (391 MB compressed), 316 MB for `postgres` |
| Logs | only the two export errors from the checks above. supervisord notes that its control socket in `/tmp` has no password (the socket is mode 0700 inside the container). supercronic notes that it is not PID 1 |
| Outbound requests | server: none (telemetry, update check and heartbeats are off, mail goes to the log). Browser: avatars of people without a profile photo come from `ui-avatars.com` (upstream, said in the description) |

## Notes for users

- Add people through the admin panel at `http://NAS-IP:18129/admin`: Users > Create, then Organizations > Edit >
  Users > Add user. The description gives these steps.
- Invitations from the Members page and "forgot password" mails are not sent (no mail server). They only appear in the
  app log.
