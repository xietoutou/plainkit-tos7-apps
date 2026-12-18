# SolidPing 0.71.0 for TOS 7: test report

Package: `plainkit-solidping` (x86_64 and aarch64). Images, used unmodified and pulled from Docker Hub for amd64 and
arm64:

- `fclairamb/solidping:0.71.0`: SolidPing 0.71.0 (https://github.com/fclairamb/solidping, AGPL-3.0), the image
  published by its author Florent Clairambault on Docker Hub (a mirror of the ghcr.io image of the project): one Go
  program with the web interface on a distroless base, SQLite by default.
- `python:3.15.3-alpine3.25`: official Python image, runs the sign-in helper (standard library only).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the images are pulled, created and started. SolidPing was used from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. The checks in the
screenshots point at the test host's private address, at example.com and at a closed port (for the incident).

## Packaging notes

- Two containers: `plainkit-solidping-login` (sign-in helper) and `plainkit-solidping` (SolidPing). Port 18194 to
  4000. SolidPing starts once the helper is healthy.
- Both run as `1000:1000` with a read-only root file system, all capabilities dropped and `no-new-privileges`.
  Ping (ICMP) checks still work: SolidPing falls back to unprivileged ICMP sockets, which Docker allows in containers.
- Sign-in. Upstream creates `admin@solidping.io` on the first start with the password of `SP_ADMIN_PASSWORD` (or a
  random one printed once in the log) and asks for a new password at the first sign-in. While that account still
  has to change its password, a start with `SP_ADMIN_PASSWORD` set puts that password back (upstream's recovery
  path for a lost first password). Upstream has no way back in after that without email. The helper builds on this:
  - it writes `login/admin-password.txt` (Email `admin@solidping.io` and a random password) when the file is
    missing and checks it (Email: a plain address, Password: 10 to 72 characters, otherwise it stops with a
    message);
  - it writes `conf/config.local.yml` (mode 600) with `auth.admin_email` and `auth.admin_password` from the file at
    every start. SolidPing reads it from its working directory (`/conf`). The password never goes into an
    environment variable;
  - when the file is changed after the install (a SHA-256 of email and password is kept in
    `data/.plainkit/applied`), it puts the first super admin account back into the first-sign-in state in the
    SQLite database before SolidPing starts: the email of the file, "must change password" set, TOTP two-factor
    authentication off (secret and recovery codes removed). SolidPing's own start-up job then sets the password of
    the file ("Reset the seeded admin password to SP_ADMIN_PASSWORD" in its log). Nothing else in the database is
    touched;
  - it keeps running and checks the file every 2 s. When it changes, the two steps above are done at once and the log
    says "restart the app to use the new password". `docker compose restart` starts both containers at the same time
    (no wait for the helper), so SolidPing then already reads the new `config.local.yml`. A missing file is only
    written again at the next start of the helper.
  A password changed in SolidPing stays until the file changes.
- Data: `data/` holds the SQLite database, uploaded files and `encryption.key` (generated on the first start,
  encrypts the credentials stored for checks and notifications). Back up the whole folder.
- Upstream defaults changed: no sample checks on a new install (`SP_SAMPLE_CHECKS=false`, upstream adds ten checks of
  public websites and DNS servers), the anonymous daily usage report is off (`SP_I_USE_BUT_DONT_WANT_TO_HELP=true`),
  the one-time "How did you hear about SolidPing?" prompt is off (`SP_APP_ACQUISITIONPROMPT=false`, its answers go to
  contact.solidping.io), the log is plain text without colour codes (`SP_LOG_FORMAT=text`).
- Upstream behaviour kept: product analytics stay off (no PostHog key is set), self-registration is off, the
  "Star on GitHub" link, every HTTP request is logged at info level (the health check runs every 60 s). The built-in
  registry for private agents reads the manifest of the server's own image version from ghcr.io at the start and
  every 5 minutes (anonymous, upstream has no switch for it). It downloads image layers only once agents are used.
- A fixed hostname (`plainkit-solidping`): SolidPing names its check worker after it.
- Not available in this package: Docker and systemd checks (they need the Docker socket or systemd of the NAS) and
  browser checks (they need a headless Chrome, upstream ships it as a separate image or container).
- Health check: `solidping healthcheck` (upstream), and a ready file for the helper.

## Results (x86_64)

- Fresh install: both containers healthy after 10 s (pull excluded). The helper logs "PlainKit: new password in
  login/admin-password.txt", SolidPing creates `admin@solidping.io`, skips the sample checks and logs "Anonymous usage
  ping is off". The package's compose file and the tested one are identical (paths aside).
- Sign-in (API and browser at the LAN address): the file password works, a wrong password and upstream's
  documented example `solidpass` are refused. The first sign-in shows "Set a new password" (new email optional),
  nothing else can be used before that. After the change the dashboard opens. The pages load nothing from other
  sites.
- Self-registration: refused with "Registration is not enabled".
- Checks: HTTP (SolidPing itself, https://example.com/), TCP, DNS and ICMP checks created, all up within a minute,
  ICMP included with all capabilities dropped. A TCP check of a closed port went down and opened a degraded and then
  a down incident.
- Restart (`docker compose restart`): stop about 0.5 s (exit 0), healthy again after 7 s, no PlainKit line, the
  password chosen in SolidPing still works, the file password is refused. The helper stops in about 0.4 s (exit 0).
- File changed while the app runs (same email, new password): within 2 s the helper logs "applied to the super admin
  admin@solidping.io, restart the app to use the new password". After `docker compose restart` the file password
  works, the account has to choose a new password again, the password chosen before is refused. The same with the
  restart started right after saving the file.
- Lost access after the email was changed and TOTP turned on: with the account renamed to `owner@example.org` at
  the first sign-in and a TOTP secret stored (sign-in then asked for the second factor), a file with
  `admin@solidping.io` and a new password gives access back: the email is `admin@solidping.io` again, TOTP is off,
  a new password is required, `owner@example.org` is refused. A file with another email (`it@example.org`) renames the
  account to it the same way. The checks are kept.
- Invalid file (a 5-character password, a line that is not an email address, no Email line): at the start the
  helper stops with "PlainKit: login/admin-password.txt needs a Password line (10 to 72 characters)" or "... needs an
  Email line with a plain address" and restarts until the file is fixed. While the app runs it logs the same line and
  changes nothing, SolidPing keeps working.
- Password reset by deleting the file: nothing happens while the app runs. At the next restart a new random password
  for `admin@solidping.io` is written and works, the previous credentials are refused.
- Containers recreated (down and up): password and data kept, no PlainKit line.
- Logs: no password (file passwords, own passwords) and not the encryption key in either container log. `conf/`
  and `login/` files and `data/.plainkit` are owner-only.
- Processes run as uid 1000 (`/app/solidping serve` and the Python helper).
- Memory: about 46 MB for SolidPing and 8 MB for the helper.
- Network, fresh install without checks, connections of the SolidPing container sampled every 5 s for 2 minutes:
  only ghcr.io:443 (the agent registry, see above). The browser loads nothing from other sites.

## Results (aarch64, QEMU)

Same compose file with the arm64 images (`docker image inspect` gives arm64 for both, `uname -m` aarch64).

- Fresh install: both containers healthy after 20 s, the same PlainKit and SolidPing start lines as on x86.
- The file password signs in, a wrong password is refused. Forced password change through the API works.
- An ICMP check was created and runs (all capabilities dropped).
- Restart: healthy again after 8 s, the password chosen in SolidPing works, the file password is refused.
- File changed while the app runs, restart 5 s later: the helper had already applied it, the new file password works
  and the chosen password is refused. File changed and restart started at once: the new file password works as well.
- No error line in the SolidPing log. Memory under emulation: about 180 MB for SolidPing and 40 MB for the helper.
- A first version of the helper did its work only at its own start. Under emulation `docker compose restart` then
  started SolidPing before the helper had written the new `config.local.yml`, and the old file password was set
  again. The file watching above was added for that, and the tests above were run with it.

## Screenshots

1. `01-sign-in.png`: sign-in page.
2. `02-new-password.png`: the first sign-in asks for a new password (and optionally another email).
3. `03-dashboard.png`: dashboard with one check down and an active incident.
4. `04-checks.png`: list of checks (ICMP, TCP, DNS, HTTP).
5. `05-check.png`: an HTTP check with its response times.
6. `06-incidents.png`: incidents of the check of a closed port.
