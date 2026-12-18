# TradeTally 2.19.0 for TOS 7: test report

Package: `plainkit-tradetally` (x86_64 and aarch64). Images, all used unmodified and pulled from Docker Hub for amd64
and arm64:

- `potentialmidas/tradetally:2.19.0`: the official TradeTally image (Apache-2.0), used for the API and for nginx.
- `postgres:18.6-alpine` and `busybox:1.37.0-musl` (creates the secrets), Docker official images.

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the images are pulled, created and started. TradeTally was used from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. The trades in the
screenshots are made up for the test (symbols `DEMA` to `DEMF`, which are not real tickers).

## Packaging notes

- Four containers: `-secrets` (busybox), `-db` (PostgreSQL), `-api` (the Node.js backend) and the web app
  `plainkit-tradetally` (nginx from the same image). Port 18180 is nginx. The API and the database have no port on
  the NAS.
- Every container runs as `1000:1000` with all capabilities dropped, `no-new-privileges` and a read-only root file
  system, with `/tmp` (and PostgreSQL's socket folder, the API's log folder) as tmpfs.
- The image's start script is not used. It runs as root, writes into the web folder and starts the API and nginx
  in one container. Here the API runs upstream's migration script (`src/utils/migrate.js`) and then
  `node src/server.js`. nginx uses upstream's site configuration with the port (8080), the backend address and
  `X-Forwarded-For` changed, and its own `nginx.conf` with the pid and temp folders in `/tmp`. `runtime-config.js`,
  which upstream's script writes into the web folder, is served from `/tmp` with the PostHog analytics off (upstream
  default without a key).
- Secrets: on the first start the database password, `JWT_SECRET` and `BROKER_ENCRYPTION_KEY` (32 random bytes
  each, hex) are written to `secrets/` (mode 600). They are read from there on every start and are not in the
  container configuration.
- Account: upstream lets the first person who signs up become the administrator, even with sign-up disabled. Here
  the API never answers before an administrator exists. While `login/admin-password.txt` does not exist, the start
  command creates a random password and writes the file (mode 644). On a new install it creates the administrator
  `admin@example.com` with it through the app's own `User` model (verified and approved, as upstream does for the
  first user). Later the password of that account (or, if the e-mail was changed, of the oldest administrator) is
  replaced through `User.updatePassword`, which clears a lockout and signs out its sessions. The file is written
  only after this succeeded.
- Sign-up: `REGISTRATION_MODE=disabled` (upstream default: `open`). It can be changed to `approval` in
  `config/settings.env`.
- `config/settings.env` is written with defaults on the first start and holds the settings that upstream only
  reads from environment variables: the address of the app (`FRONTEND_URL`, required by upstream, used for links
  in e-mails and calendar feeds and as the allowed origin), the sign-up mode, the market data provider and keys,
  local AI servers, SMTP and the Web Mentions feed download. Only these names are read, each line is exported as
  it is, nothing in the file is run. Windows line endings are removed.
- Origin check: the API refuses requests whose `Origin` is not `FRONTEND_URL`. nginx removes the `Origin` header
  when it is the address the request was sent to, so the app works at any NAS address before `FRONTEND_URL` is
  set. Requests from other sites keep their `Origin` and are refused as upstream does.
- `TRUST_PROXY=1` with nginx setting `X-Forwarded-For` to the client address. Upstream's default counts every
  request coming through its nginx as one client, so 10 sign-in attempts from anywhere would block sign-in for
  everyone for 15 minutes.
- `TELEMETRY_DISABLED=true` (anonymous error reporting off) and `ENABLE_SWAGGER=false` (no API docs page).
- Health checks: nginx and API `GET /api/health`, PostgreSQL `pg_isready`, secrets: the three files exist.

## Results (x86_64)

- Fresh install: all four containers healthy after about 20 s (pull excluded). API process uid 1000. The log shows
  the migrations and "created the administrator admin@example.com, password in login/admin-password.txt". The
  package's compose file and the tested one are identical (paths aside).
- Sign-in in the browser with the file password at the LAN address: dashboard. 63 made-up trades were added through
  the app's API with the browser session (`201`), then shown on the dashboard, the trade list, the calendar and
  the reports (screenshots).
- Sign-up: `POST /api/auth/register` answers `403` ("registration disabled"). With `REGISTRATION_MODE=approval`
  set in `config/settings.env` (with Windows line endings in the file) and the API restarted: sign-up `201`
  "wait for admin approval", sign-in of the new user `403` "pending admin approval", the administrator approved
  the user through the admin user list API (`200`), then the user's sign-in `200`.
- A sign-in request with `Origin: http://evil.example` is refused (`403` "Origin is not allowed").
- Rate limit: after 10 sign-in attempts in 15 minutes `429`. Three more attempts with a new `X-Forwarded-For` and
  `X-Real-IP` each stayed `429`. A request from another client address was not blocked (`401` for the wrong
  password).
- Restart (`docker compose stop` / `start`): all containers stop in about 2 s with exit code 0. Healthy again after
  about 9 s. Data, sign-in and the open browser session kept.
- Password reset: deleted `login/admin-password.txt` and restarted the API. The log shows "new password for
  admin@example.com in login/admin-password.txt". The new password works (`200`), the old one is refused (`401`)
  and the session that was open before answers `401`.
- No secret in any log: the logs of all four containers (7443 lines) contain neither the old nor the new password,
  the database password, `JWT_SECRET` nor `BROKER_ENCRYPTION_KEY`.
- Memory: nginx 3 MB, API 114 MB, PostgreSQL 57 MB.
- Without a market data key the API logs warnings ("FINNHUB_API_KEY is not configured", failed earnings calendar
  requests). Upstream behaviour, mentioned in the app description.
- Requests to other hosts: the API downloads the public Web Mentions news feeds at start and every hour (SEC,
  Federal Reserve, IMF, World Bank, Yahoo Finance, MarketWatch). The browser loads a badge image from
  betterlaunch.co on the sign-in page and company logos from assets.parqet.com and images.financialmodelingprep.com
  for the symbols of the trades. All by upstream, listed in the privacy note.

## Results (aarch64, QEMU emulation)

- All images are arm64 (`uname -m` in the API container: `aarch64`). Fresh install healthy after about 1 minute
  including the pull.
- Sign-in, the sign-up refusal (`403`), the cross-site refusal (`403`), adding trades (`201`), the approval sign-up
  flow from `config/settings.env` and a restart (stop in about 2 s, exit code 0, healthy after 9 s, trades kept):
  same as on x86_64.
