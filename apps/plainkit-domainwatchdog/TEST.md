# Domain Watchdog 1.4.7 for TOS 7: test report

Package: `plainkit-domainwatchdog` (x86_64 and aarch64: `maelgangloff/domain-watchdog:v1.4.7`, the official image of
the Domain Watchdog project on Docker Hub for amd64 and arm64, with `postgres:18.7-alpine3.25`,
`valkey/valkey:9.0.9-alpine3.25` and `busybox:1.37.0-musl`). The images are used unmodified (Domain Watchdog:
AGPL-3.0-or-later).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directories are owned by 1000:1000, then the images are pulled, created and started. Domain Watchdog was
used from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- Five services, all `user: 1000:1000`, all capabilities dropped, `no-new-privileges`, read-only root file system
  except PostgreSQL: `secrets` (busybox, writes the random secrets, the login file, `config/settings.env` and the
  Markdown pages on the first start), `db` (PostgreSQL), `valkey` (queue of the background jobs), the web app
  (FrankenPHP on port 8080, published as 18162) and the `worker` (Symfony Messenger and Scheduler: domain lookups,
  watchlist checks, notifications).
- Package revision 2 (1.4.7.2): Valkey runs with `--ignore-warnings ARM64-COW-BUG`. On arm64 Valkey tests the
  kernel for an old copy-on-write bug at start and exits when the test fails, so the web app and the worker, which
  wait for a healthy Valkey, never started (seen in the aarch64 review of 1.4.7.1 and reproduced on arm64 under
  QEMU). The bug can only affect Valkey's background snapshot of the job queue, which the scheduler fills again.
- The image runs as root with an entrypoint that may run Composer. The package replaces it with a start script that
  does the same steps as uid 1000: Symfony cache warm-up in `web/` (or `worker/`) on the disk, wait for the
  database, Doctrine migrations, RDAP server list update, JWT key pair. Caddy runs on `:8080`, plain HTTP, with its
  admin API off and its own files in `/tmp`.
- The image's `frankenphp` binary carries the file capability `cap_net_bind_service`, which cannot be executed with
  all capabilities dropped (`exec: Operation not permitted`). The start script copies it to `web/.bin/` on the data
  disk (a copy has no file capability) and runs the copy. Port 8080 needs no capability.
- The image bakes a fixed `APP_SECRET` and JWT passphrase into `.env.local.php`. The package generates its own on the
  first start (`secrets/`) and passes them as environment variables.
- `HTTP_SECURE_COOKIE=false`, because the app is opened over plain HTTP on the LAN. Symfony treats variables starting
  with `HTTP_` as request headers and keeps the image's value (`true`) unless PHP puts the environment into `$_ENV`,
  so the package adds `variables_order = "EGPCS"` in a PHP ini file in `/tmp`. Without it the login cookie is
  `Secure` and browsers drop it on HTTP.
- New installs: the upstream update job reads the IANA TLD list before the ICANN gTLD list, so its first run marks
  every TLD as a country code TLD, and the domain page then fails in the browser for `.com`, `.org` and other
  gTLDs (`Intl.DisplayNames` RangeError) until the monthly update. The package queues the job twice at each start;
  the worker runs them one after the other and the second run sets the types right.
- Account: sign-ups are off (`REGISTRATION_ENABLED=false`). The account comes from `login/admin-password.txt`
  (Email and Password lines, random password). When the file changes (a SHA-256 of both is kept in `state/`), the
  next start sets that password (bcrypt, accepted by Symfony's `auto` hasher), renames the previous account to the
  new e-mail address if it changed, or creates it, and makes a new JWT key pair so that every open session ends. The
  file is checked first (valid e-mail address, password of 12 to 72 characters, different from the address),
  otherwise the container stops with a clear `PlainKit:` message.
- E-mail: `config/settings.env` is read by the web app and the worker, only the names `MAILER_DSN`,
  `MAILER_SENDER_EMAIL` and `MAILER_SENDER_NAME` are used. Chat webhooks are set per watchlist in the web UI.
- Upstream expects the texts of the home, login side panel, FAQ, terms and privacy pages in `public/content`. The
  package writes short English Markdown files to `content/` on the first start (editable, mounted read-only).

## Results

| Test | Result |
|---|---|
| Fresh install: all five containers healthy, web app and worker processes uid 1000, CapEff 0, NoNewPrivs 1, read-only root, no anonymous volumes | PASS |
| Login file created (random password, mode 644), account created in the database, secrets mode 600 | PASS |
| `/api/config`: `registerEnabled false`. `POST /api/register`: 401 "Registration is disabled on this instance", no user added | PASS |
| Anonymous: `/api/me`, `/api/watchlists`, `/api/domains/...` 401 | PASS |
| Wrong password: 401. Browser login with the file's address and password: `BEARER` cookie without `Secure`, `/api/me` 200 | PASS |
| Domain lookup (wikipedia.org, debian.org): registrar, status codes, timeline and diagram shown, gTLDs typed correctly (155 ICANN gTLDs, 1266 gTLD rows after the second update) | PASS |
| Watchlist with three domains and an ntfy webhook (`ntfy://<LAN IP>:18999/dwtest?secureHttp=off`): test notification received by a local receiver | PASS |
| Tracking table: the three domains with expiry dates and EPP status codes after the worker checked them | PASS |
| `MAILER_DSN` and `MAILER_SENDER_EMAIL` in `config/settings.env` (CRLF): present in the worker's PHP process, other names ignored, test mail delivered to a local SMTP sink | PASS |
| Restart with the file unchanged: saved browser session still logged in | PASS |
| New e-mail address and password in the file (CRLF) + restart: old session "Invalid JWT Token", old address refused, new login works, account renamed with its watchlist | PASS |
| Password too short / invalid e-mail address: container stops with a `PlainKit:` message until the file is fixed | PASS |
| Uninstall and reinstall with data kept: migrations up to date, account, watchlist and saved session kept | PASS |
| Memory: about 210 MB web app, 85 MB worker, 35 MB PostgreSQL, 10 MB Valkey | PASS |
| 1.4.7.2, arm64 images under QEMU (Cortex-A53 profile): Valkey stays up and saves its snapshot (1.4.7.1: Valkey exited in a loop with the ARM64-COW-BUG message). The web app itself cannot run under QEMU user emulation (PHP timer_create is not emulated), so this run covers Valkey, PostgreSQL and the secrets step on arm64 | PASS |
| 1.4.7.2 on x86_64: fresh install, all five services healthy, anonymous API 401, registration closed, login with the file's address and password works | PASS |

## Notes for users

- Lookups go to the RDAP servers of the registries over the internet. Some registries answer only a limited number
  of requests per hour.
- The calendar (iCal) and RSS links of a watchlist open without login for anyone who has the link.
- The first start takes a minute or two while the TLD, RDAP server and registrar lists are downloaded.
