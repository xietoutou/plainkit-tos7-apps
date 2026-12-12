# GlitchTip 7.0.1 for TOS 7: test report

Package: `plainkit-glitchtip` (x86_64 and aarch64: `glitchtip/glitchtip:7.0.1`, `postgres:18.7-alpine3.25` and
`busybox:1.37.0-musl` are published for both on Docker Hub). The application image is the official GlitchTip image
(MIT), unmodified.

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directory is owned by 1000:1000, then the images are pulled, created and started. The app was opened from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- Three containers, all with `user: 1000:1000` and `no-new-privileges`: `-secrets` (busybox; writes a random database
  password, secret key and the first password of `admin@glitchtip.example`, owner-only, plus
  `login/admin-password.txt`, mode 644, readable with File Manager, and the two editable files `config/public-url.txt`
  and `config/email.txt`), `-db` (PostgreSQL 18 with `max_locks_per_transaction=512`, as the GlitchTip install guide
  asks for its partitioned tables) and GlitchTip (port 8000 as 18132). `-secrets` and GlitchTip have a read-only root
  filesystem and all capabilities dropped. GlitchTip 7 runs as one process (web server, task worker and scheduler).
  Valkey is optional upstream and left out (`VALKEY_URL=` empty): the task queue and cache use PostgreSQL.
- Start script of GlitchTip: reads the database password and secret key from the secrets folder, waits until
  PostgreSQL answers (after a reboot Docker starts all containers at once), runs `manage.py init_database`
  (migrations, partitions), creates the superuser `admin@glitchtip.example` when there is no user yet, then starts
  the image's own `bin/start.sh` with `SKIP_INIT=true`. The `.example` domain is used because GlitchTip validates
  e-mail addresses and refuses `.local` (the profile API answered 500 with `admin@glitchtip.local`).
- Address: GlitchTip puts `GLITCHTIP_DOMAIN` into the DSN of each project and into the links of e-mails. The package
  reads it from `config/public-url.txt` when the first line is an `http(s)://host[:port]` address. The file starts as
  `http://NAS-IP:18132`, so the DSN shows the right port and a visible placeholder, and the description tells the
  user to write the NAS address there. Pages themselves work with any address (`ALLOWED_HOSTS` stays `*`).
- Accounts: `ENABLE_USER_REGISTRATION=false` and `ENABLE_ORGANIZATION_CREATION=false` (only the superuser creates
  organizations). GlitchTip invites only people who already have an account, so accounts are created by the
  superuser in Django admin (`/admin/`, upstream's `ENABLE_ADMIN` default), then invited in Organization > Members.
- E-mail: with no mail server, GlitchTip would skip every e-mail, and an invitation could never be accepted. The
  package sets Django's file backend (`EMAIL_FILE_PATH=/mail`), so each e-mail is saved in the `mail` folder and the
  invitation link can be opened from there. If `EMAIL_URL=` in `config/email.txt` is filled in, it is passed to
  GlitchTip and e-mail goes to that SMTP server, sender `DEFAULT_FROM_EMAIL` from the same file.
- `GLITCHTIP_UPTIME_ALLOW_PRIVATE_IPS=true`, so uptime monitors can check other services in the LAN (the main use on
  a NAS). Alert webhooks keep upstream's block of private addresses. `LOG_LEVEL=WARNING`: at INFO the task scheduler
  writes three lines every second.
- Password reset: if a file named `reset-admin-password` exists in the `login` folder, the start script sets the
  password of `admin@glitchtip.example` back to the one in the secrets folder, deletes its two-factor authenticators
  and deletes the marker.
- Healthchecks: the image's `healthcheck.py` (`/_health/`), `pg_isready`, and the secret files for `-secrets`.

## Results

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` | check passed (x86_64 and aarch64 packages) |
| Start-up | fresh install: all three containers healthy after about 25 seconds, migrations applied, "PlainKit: created the superuser admin@glitchtip.example" |
| Sign-in | from the LAN IP: `admin@glitchtip.example` with the password file opens the home page. `window.isSecureContext` is false and nothing in the tested pages needed it: the copy buttons fall back to `execCommand("copy")` and copied the DSN |
| Organization, team, project | organization "Acme Studio", team "backend" and the Python project "Shop Backend" created through the web pages. With `config/public-url.txt` set to the test host and a restart, the DSN on the project page is `http://<key>@<LAN IP>:18132/1` (screenshot 04) |
| Events | errors, a message and a transaction sent with the official Python SDK (`sentry-sdk` 2.78.0) from another container: 7 events grouped into 4 issues with stack trace, source lines, local variables, tags, user, release and environment (screenshots 01 and 02). The transaction is listed under Performance, the release under Releases. Sending with a wrong DSN key answers 401 "Invalid DSN" |
| Source maps | `sentry-cli 3.8.4 sourcemaps upload` with an API token: "Uploaded files", stored in `uploads/file_blobs` |
| Uptime monitors | a monitor on the app's own `http://<LAN IP>:18132/_health/` is Up, one on a closed port of the same host is Down (screenshot 03) |
| Anonymous access | the API answers 401 (`/api/0/organizations/`, `/api/0/users/me/`, issues, project keys), `/admin/` redirects to the Django admin login. The register page says "Registration is currently unavailable", and a sign-up request with a valid CSRF token is refused (403) |
| Second user | `lena@shop.example` created in Django admin (Users > Add), invited as Member. With the default settings the invitation was saved in `mail/` with its link `http://<LAN IP>:18132/accept/...`. Signed in as lena, the link shows "Join Acme Studio", and after "Accept invitation" she sees the issues. As a Member her API calls to invite someone (as admin), delete the project and create an organization answer 403, and `/admin/` sends her to the Django admin login |
| SMTP | a test SMTP server (aiosmtpd) in `config/email.txt` as `EMAIL_URL=smtp://<host>:2525`, sender `errors@shop.example`, and a restart: the password reset e-mail for lena arrived there with that sender and a link to the LAN address. The file was set back to empty afterwards |
| Password change | through the account API with the current password: the old password is refused afterwards |
| Password reset | `login/reset-admin-password` created and the app restarted: "PlainKit: the password of admin@glitchtip.example was reset to the one in login/admin-password.txt", the marker is deleted, the file password signs in, the changed one is refused |
| Uninstall + reinstall (data kept) | healthy again after about 15 seconds, organization, users, issues and monitors unchanged, the superuser is not created again |
| Reboot order | PostgreSQL stopped, GlitchTip restarted, PostgreSQL started 20 seconds later: GlitchTip waits, then healthy, no restarts and no errors in the log |
| Memory | about 235 MB for GlitchTip, 75 MB for PostgreSQL, under 1 MB for `-secrets` at rest. Image size: 699 MB for `glitchtip/glitchtip` (245 MB compressed), 316 MB for `postgres` |
| Logs | no tracebacks except one 500 from upstream when a team is created with a slug that already exists (unique-key error, the team is not duplicated). A warning at start says `ALLOWED_HOSTS` is the wildcard (needed so any NAS address works) |
| Outbound requests | browser: none on the tested pages (issues, issue, performance, releases, uptime, projects, members, Django admin). Server: only what the user sets up (alert webhooks, uptime monitors, SMTP, the Sentry importer). Stripe, Chatwoot and social sign-in stay off because their settings are empty |
