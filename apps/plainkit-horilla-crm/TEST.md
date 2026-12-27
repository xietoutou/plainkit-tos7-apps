# Horilla CRM 1.20.0 for TOS 7: test report

Package: `plainkit-horilla-crm` (x86_64 and aarch64). Images, used unmodified and pulled from Docker Hub:
`horilla/horilla-crm:1.20.0` (the project's own image, Horilla CRM: LGPL-2.1), `postgres:16.16-alpine3.25`,
`valkey/valkey:9.2.2-alpine3.25` and `alpine:3.25.0`.

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the images are pulled, the containers are created and started.
Horilla CRM was used from a browser outside the Docker host's network, through the published port over plain HTTP.
All companies, people and deals were made up for this test, with `example.com` addresses.

## Packaging notes

- Six containers, the same split as upstream's compose file: `secrets` (makes the random passwords once, then
  idles), PostgreSQL, Valkey (Redis), the web app (uvicorn on port 8000, published as 18251), a Celery worker and
  a Celery beat scheduler. Only the web app has a published port.
- Upstream protects its first-start wizard (Initialize Database: admin account, company, role, stages) and its demo
  data loader with an "init password" (`DB_INIT_PASSWORD`). Upstream's compose file ships a fixed one. Here it is
  random, made on the first start into `login/setup-password.txt`, and read at each start of the web app. The
  wizard only runs while there is no user, after that both pages redirect to the start page.
- The database and Redis passwords and the signing key are random (in `secrets/`, 600). They are put together into
  `DATABASE_URL` and `REDIS_URL` inside the start command, so they do not show in `docker inspect`. The worker and
  beat get a random init password of their own (they never show the wizard), so the app does not try to write an
  `.init_password` file into the image.
- `DEBUG=0` (upstream's default is on), `ENVIRONMENT=production`, `TRUSTED_PROXIES` empty, so clients cannot set
  their own address with forwarded headers. `ALLOWED_HOSTS` stays at upstream's default, the app checks the origin
  of form posts against the address it is opened with.
- All containers run as `1000:1000` with all capabilities dropped and `no-new-privileges`. `secrets` and Valkey
  also have a read-only root file system. The web app cannot have one: at each start upstream's entrypoint compiles
  the translations (2591 `.po` files, the image ships no `.mo`) next to the sources and collects the static files.
- Upstream 1.20.0's demo data has phone numbers of up to 17 characters for a 15 character column, so on
  PostgreSQL "Load Demo Data" stopped at `users.json` and rolled back. Before start the web app removes the spaces
  from those numbers (same digits, 52 numbers). No other demo file has a value that is too long (checked against
  the field lengths of all 41 files).
- Valkey runs with `--ignore-warnings ARM64-COW-BUG` (on arm64 it otherwise exits when its kernel self-test fails).
- `OPENBLAS_NUM_THREADS=1` and `OMP_NUM_THREADS=1`: numpy (used by reports and data import) otherwise starts one
  busy math thread per CPU core in every process. Uvicorn gets `--timeout-worker-healthcheck 60`: by default it
  restarts a worker that does not answer within 5 s, which on a slow CPU can happen while the app is still loading.
- The web app's health check allows up to an hour for the first start, so a slow NAS can finish the migrations
  before the worker and beat are started.

## Results (x86_64)

| Test | Result |
|---|---|
| Fresh install: all six containers healthy after about 3 minutes (database migrations and translations on the first start), later starts in about 30 s. Every process uid 1000, CapEff 0, no privileged mode, no host network. Writing to `/usr`, `/etc` and `/app` fails | PASS |
| Sign-in page with Initialize Database and Load Demo Data. Initialize Database with the password from `login/setup-password.txt`: sign up (admin account), company (Germany, Euro), role, default lead stages, default opportunity stages, then the dashboard. A wrong setup password is refused (the page stays empty, a reload starts again) | PASS |
| After the setup `/initialize-database/` and `/load-data/` redirect to the start page | PASS |
| Sign-in with the new account, wrong password "Invalid credentials" | PASS |
| Ten leads, five accounts, five contacts and eight opportunities added. A lead created in the browser form (Create Lead, Save) opens its record page. Leads and opportunities as kanban boards by stage, accounts list, dashboard counts | PASS |
| Password changed in My Settings, Change Password: old password refused, new one works, also after a restart | PASS |
| `docker stop`: web 1.1 s, worker 3.1 s, beat 1.1 s, database 0.6 s, Valkey 0.7 s, all exit 0. Web killed, then started: answers after about 30 s. compose down and up: all records still there, the setup password and secrets unchanged | PASS |
| Fresh install, Load Demo Data with the setup password, smallest sizes: all 41 files loaded (100 leads, 100 accounts, 100 opportunities), sign-in `admin` / `admin` as upstream says | PASS |
| No database password, Redis password, signing key or setup password in the logs or in `docker inspect` | PASS |
| Browser: the app's host, `ui-avatars.com` (company picture) and `fonts.gstatic.com` (Inter font). WebSocket for notifications on the app's own host. Containers (web, worker, beat): no outside connections during a 130 s watch | PASS |
| Phone sized window (390 x 844): opportunities board | PASS |
| Memory: web about 600 MB, worker 370 MB, beat 210 MB, database 170 MB, Valkey 16 MB. Images: about 800 MB (Horilla) + 310 MB (PostgreSQL) + 52 MB (Valkey) + 8 MB (Alpine) | PASS |

## Results (aarch64)

Same package with the arm64 images, run on the x86_64 host under QEMU user emulation, so all times are far longer
than on a real ARM NAS.

| Test | Result |
|---|---|
| All six containers run arm64 code (`uname -m` aarch64), every process uid 1000, CapEff 0 | PASS |
| First start: migrations, translations and static files done under emulation, then the web app healthy, worker and beat started and healthy | PASS |
| Load Demo Data with the setup password: 100 leads, 100 accounts, 100 opportunities, 25 users | PASS |
| Sign-in `admin` / `admin`: dashboard, leads and opportunities pages open | PASS |
| Re-run on x86_64 with the final package (thread limits, worker health check timeout): fresh install healthy, demo data, sign-in and the same pages | PASS |

## Notes for users

- Keep `login/setup-password.txt`: it is only needed for the setup wizard and the demo data loader, both of which
  work only on an empty install.
- Load Demo Data makes the sign-in `admin` with password `admin` (upstream's demo data). Change it right away, or
  reinstall before real use.
- Sending mail needs an SMTP server set up in Settings. Exchange rates are fetched from online services only if
  several currencies are turned on for the company.
