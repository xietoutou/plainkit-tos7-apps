# DefectDojo 3.6.100 for TOS 7: test report

Package: `plainkit-defectdojo` (x86_64 and aarch64). Images, all official multi-arch images from Docker Hub, used
unmodified:

- `defectdojo/defectdojo-django:3.6.100` (web app, background worker and scheduler, DefectDojo: BSD-3-Clause)
- `defectdojo/defectdojo-nginx:3.6.100` (static files and proxy)
- `postgres:18.6-alpine`, `valkey/valkey:9.1.2-alpine`, `alpine:3.25.0` (creates the keys once)

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the images are pulled, created and started. DefectDojo was used from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. The scan results in the
screenshots are a made-up CSV file with fictional hosts under `example.test`.

## Packaging notes

- Seven long-running containers, no one-shot containers: secrets, postgres, valkey, the web app (service `plainkit-defectdojo`, uwsgi), celeryworker,
  celerybeat, nginx. Every container runs as `1000:1000` with a read-only root file system, all capabilities
  dropped and `no-new-privileges`. Port 18177 is nginx (8080 in the container).
- Keys: the `secrets` container (Alpine) creates `secret-key` (Django), `aes-key` (encrypts stored tool
  credentials), `db-password` and `db-url` once, mode 600, and then only sleeps. The other containers mount the
  folder read-only and read the values through upstream's `*_FILE` variables (`/secret-file-loader.sh`).
  Upstream's compose file ships fixed example keys and passwords.
- Settings (environment): `DD_DEBUG=False`, `DD_ALLOWED_HOSTS=*` (opened by IP or host name),
  `DD_OS_MESSAGE_ENABLED=False` (upstream loads a product banner from storage.googleapis.com on every page),
  `DD_FORGOT_PASSWORD=False` and `DD_FORGOT_USERNAME=False` (there is no mail server), `DD_RATE_LIMITER_BLOCK=True`
  with `DD_RATE_LIMITER_RATE=5/m` (upstream only logs by default), two uwsgi processes with four threads each.
- Initialization: the uwsgi container runs upstream's `/entrypoint-initializer.sh` before the server on every
  start (migrations, and on a new install the admin account and the default data). Upstream prints a generated
  admin password in the log if none is set: here a throwaway random password is passed in the environment of that
  one step and never written anywhere. A random `DD_JIRA_WEBHOOK_SECRET` is passed the same way.
- Account: while `login/admin-password.txt` does not exist, a random password is set with Django
  (`manage.py shell`) for `admin`, or for the only superuser if `admin` was renamed, and written to the file with
  mode 644. If the step fails the container exits and is restarted, the server never runs without the file.
- nginx: upstream's nginx entrypoint edits its own config with `sed -i`, which does not work on a read-only file
  system. The package writes the two lines it would change (`uwsgi_pass` and the upstream server) into a tmpfs and
  starts nginx directly with upstream's config.
- Valkey keeps a snapshot every minute when something changed (`--save 60 1`).
- Health checks: secrets (files present), postgres (`pg_isready`), valkey (`PING`), web app (`/login` on uwsgi's
  HTTP port, start period 30 minutes for the first migrations on slow models), celeryworker (worker process holds
  its connection to Valkey, read from `/proc`), celerybeat (scheduler process running), nginx (`/nginx_health`).
  celeryworker, celerybeat and nginx start only after the web app is healthy (migrations done).

## Results (x86_64)

- Fresh install: all containers up, nginx serves the sign-in page about 40 s after the start, password file
  written. The log contains no password. Key files mode 600, processes uid 1000.
- Sign-in in the browser as `admin` with the file password: dashboard. There is no sign-up link and no
  forgot-password link.
- Import: API token from `/api/v2/api-token-auth/`, a Generic Findings Import of a CSV file with 5 findings
  (product, engagement and test created automatically): 5 findings, shown in the product, the findings list and
  the finding pages. The background worker ran the jobs of the imports (post-processing and deduplication of the findings,
  search index, notifications), all succeeded.
- Files: an image attached to a finding is stored as `media/uploaded_files/<uuid>.png`. Without a session
  `/media/...` and `/access_file/...` redirect to sign-in. Signed in as admin: 200.
- Without a session: API 403, pages redirect to sign-in, `/admin/` 302.
- Users: `alice` added by the administrator (not a superuser, no product role). alice sees 0 findings, admin's
  finding and file 404, the user list 403.
- Brute force: after 5 sign-in attempts within a minute the answer is 400 and even the correct password is refused,
  also with a forged `X-Forwarded-For` or `X-Real-IP` for every attempt. The API token endpoint is limited the
  same way. Both work again after about a minute. HTTP basic authentication on the API is disabled (403 even with
  the right password).
- Reinstall (`down` + `up`, data kept), restart of all containers, `docker kill` of uwsgi and postgres and start:
  5 findings, users and the attached file kept, password file and keys unchanged.
- Recovery: password file deleted, uwsgi restarted: a new password is written, it works, the old one is refused,
  no password in the log.
- Memory: about 740 MB in total (uwsgi about 300 MB, celeryworker and celerybeat about 170 MB each, postgres 30 to
  70 MB, nginx and valkey about 10 MB each).
- Outside connections: none from uwsgi, celeryworker or celerybeat during the tests (checked with the open TCP
  connections of the containers). Browser requests: none left the NAS on the sign-in page, dashboard, product,
  findings list and finding page. The menu has an "Upgrade to Pro" link to the vendor web site, it is only a link.

## aarch64

The arm64 images were installed with the same package under QEMU user emulation on the same host, because no arm64
NAS was available. Emulation is many times slower than a real arm64 CPU.

- All seven containers run arm64 code (`uname -m` aarch64).
- First start: the database migrations took about 18 minutes under emulation, the sign-in page answered after about
  23 minutes. This showed that uwsgi's health check needs a long start period: with the first version of the
  package uwsgi was marked unhealthy during the migrations and the containers that wait for it were not started.
  The package now uses a start period of 30 minutes (a check that passes earlier makes it healthy at once).
- Password file written. API token, Generic Findings Import of the CSV file (201), 5 findings.
- Recreate of all containers with the 30 minute start period (the later renaming of the web app service and the
  health checks of the two Celery containers were tested on x86_64 only): password file unchanged, 5 findings, sign-in works (ready
  after about 18 minutes under emulation, upstream's initializer checks migrations and default data on every start).
- Background worker: ready after about 8.5 minutes under emulation, then a second import was processed and the
  worker's jobs succeeded (search index updates).
- Memory under emulation: about 850 MB in total.

## Outside services

- None by default. Only when an administrator sets them up: Jira and GitHub integration, notifications to Slack,
  Microsoft Teams, e-mail or webhooks, and tool configurations that pull results from other services.

## Notes for users

- Sign in as `admin` with the password from `login/admin-password.txt`. Add people on the Users page in the side
  menu and give them roles on product types or products.
- Lost password: delete the file and restart the app.
- Scan results can be uploaded in the web app (Findings, Import Scan Results) or by build pipelines through the
  REST API (`/api/v2/import-scan/` with an API token from the user menu).
