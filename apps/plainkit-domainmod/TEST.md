# DomainMOD 5.01.0 for TOS 7: test report

Package: `plainkit-domainmod` (x86_64 and aarch64). Images, all used unmodified and pulled from Docker Hub for amd64
and arm64:

- `domainmod/domainmod:5.01.0`: the official DomainMOD image (GPL-3.0), used for the web app and the scheduled
  tasks.
- `mariadb:11.8.10-noble` and `busybox:1.37.0-musl` (creates the secrets), Docker official images.

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the images are pulled, created and started. DomainMOD was used from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. The registrars, accounts
and domains in the screenshots are made up for the test (domains under the reserved `.test` top-level domain).

## Packaging notes

- Four containers: `-secrets` (busybox), `-db` (MariaDB), the web app `plainkit-domainmod` (Apache and PHP) and
  `-cron` (DomainMOD's scheduled tasks). Port 18181 is Apache. The database has no port on the NAS.
- Web app, cron and secrets run as `1000:1000` with all capabilities dropped, `no-new-privileges` and a read-only
  root file system (`/tmp` and Apache's run and lock folders as tmpfs). MariaDB runs as `1000:1000` with all
  capabilities dropped.
- The image's entrypoint is not used. It runs as root to change the uid of its user, chown the files, write all
  environment variables to `/etc/environment` and start cron. Instead:
  - the program files are copied from the image into `app/` when `app/` holds another version (upstream copies
    them into its volume the same way), so a newer image brings its files,
  - `_includes/config.inc.php` is written on every start (mode 600) with the database settings, DomainMOD's
    `$secret_key` (encrypts saved registrar and provider logins and MFA secrets, upstream's recommended setting)
    and a `$cron_key` derived from it, so `cron.php` cannot be started over the web by others (`403`); the cron
    container runs it on the command line, which needs no key,
  - Apache runs on port 8080 from a copy of its configuration in `/tmp`.
- Secrets: on the first start the database passwords and the secret key (32 random bytes each, hex) are written to
  `secrets/` (mode 600). They are not in the container configuration.
- Account: upstream's first run is a web installer that whoever opens the page first completes, choosing the
  administrator. Here, on a new install, the start command runs that installer itself before Apache starts: it
  starts PHP's built-in server on 127.0.0.1 inside the container and goes through the installer's own pages
  (language, currency USD, time zone Etc/UTC, administrator, system e-mail) with their security tokens, then stops
  that server. The administrator is `admin` with a random password, written to `login/admin-password.txt`
  (mode 644) only after the install succeeded. Later starts keep it. Deleting the file and restarting sets a new
  password for `admin` (or, if it was renamed, the oldest administrator) and clears the wrong password counters.
  DomainMOD keeps the password hash in each session and compares it on every request, so sessions that were open
  end.
- Scheduled tasks: `cron.php` every 10 minutes, as in upstream's image, in its own container. The image's stop
  signal is Apache's (`SIGWINCH`), so this container uses `SIGTERM`.
- Health checks: web app `GET /manifest.php` (upstream's own check, no database needed), cron: its loop is alive,
  MariaDB `healthcheck.sh`, secrets: the three files exist.

## Results (x86_64)

- Fresh install: all four containers healthy after about 35 s (pull excluded). The log shows "copying DomainMOD
  5.01.0 into app/", "running the DomainMOD installer" and "created the administrator admin, password in
  login/admin-password.txt". The installer pages afterwards redirect to the dashboard. The package's compose file
  and the tested one are identical (paths aside).
- Sign-in in the browser with the file password: dashboard. Added two registrars, two registrar accounts, fees for
  `.test` and eight domains through the web forms (screenshots: dashboard with renewal costs, domain list, Renew or
  Drop).
- Scheduled tasks: with every task made due, one run of `cron.php` in the cron container ran them all as uid 1000.
  Results: success or nothing to do, except Send Expiration Email, which failed because no mail server is set up yet
  (mentioned in the app description). `cron.php` over the web without the key: `403`.
- Wrong passwords: after 10 for `admin`, the 11th attempt and then the right password got "Too many failed
  sign-ins. Please sign in again in 15 minutes". Deleting the password file and restarting cleared it: the new
  password worked at once.
- Password reset: the log shows "new password for admin in login/admin-password.txt". The new password works, the
  old one is refused ("Login Failed").
- Restart (`docker compose stop` / `start`): all containers stop in about 3 s with exit code 0. Healthy again after
  about 9 s, data kept. Sessions are kept in `/tmp`, so a restart signs users out (upstream keeps idle sessions for
  24 minutes).
- No secret in any log: the logs of all four containers contain neither the database passwords, the secret key,
  nor the old or new administrator password. The password is not in any file under `app/`.
- Memory: web app 36 MB, cron 1.5 MB between runs, MariaDB 137 MB.
- The browser loaded nothing from other hosts. The scheduled tasks contacted raw.githubusercontent.com (version
  check) and data.iana.org / www.iana.org (RDAP and WHOIS server lists for the domain refresh). Listed in the
  privacy note.

## Results (aarch64, QEMU emulation)

- All images are arm64 (`uname -m` in the web container: `aarch64`). The installer, sign-in, adding the same
  registrars, accounts, fees and domains, a run of all scheduled tasks, the password reset and a restart (stop in
  about 4 s, exit code 0, healthy after 9 s, 8 domains kept): same as on x86_64.
- Under QEMU the MariaDB image's first-start setup sometimes needed longer than the 30 seconds its entrypoint waits
  for the temporary server ("Unable to start server"). The same happened with the image alone, outside this
  package, with and without the package's options. The database was then set up again from an empty folder until
  it succeeded (third try), and the rest of the test ran on it. This is a speed issue of the emulation, as on
  x86_64 the setup takes a few seconds.
