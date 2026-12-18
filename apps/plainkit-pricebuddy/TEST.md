# PriceBuddy 1.1.5 for TOS 7: test report

Package: `plainkit-pricebuddy` (x86_64 and aarch64). Images, all used unmodified and pulled from Docker Hub for amd64
and arm64:

- `jez500/pricebuddy:v1.1.5`: the official PriceBuddy image (GPL-3.0), used for the web app, the queue worker and
  the scheduler.
- `jez500/seleniumbase-scrapper:v1.0.1`: the browser scraper service from the same author that upstream's compose
  file uses.
- `mysql:8.4.13` (MySQL 8.4 LTS, Docker official image) and `busybox:1.37.0-musl` (creates the secrets).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the images are pulled, created and started. PriceBuddy was used from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. The products in the
screenshots come from a small demo shop page made for the test (two host names, `shop-a.example` and
`shop-b.example`, on the test network). Their older prices were added to the database for the screenshots. The
functional tests also used the public scraping sandbox books.toscrape.com.

## Packaging notes

- Six containers: `-secrets` (busybox), `-db` (MySQL), `-scraper`, the web app `plainkit-pricebuddy`, `-worker`
  (`php artisan queue:work`) and `-scheduler` (`php artisan schedule:work`). Port 18179 is Apache in the web app
  container. The database and the scraper have no port on the NAS.
- Every container runs as `1000:1000` with all capabilities dropped and `no-new-privileges`. Web app, worker,
  scheduler, scraper and secrets have a read-only root file system, with `/tmp` (and Apache's run and lock folders
  and Laravel's `bootstrap/cache`) as tmpfs.
- The image's start script is not used. It prints every environment variable (database password included) and the
  first password to the log, and runs Apache, cron and the queue worker as root under supervisord. The package's
  start command runs upstream's own setup command `buddy:init-db` (tables and the preset shop list on a new install,
  migrations later), builds Laravel's caches in memory and starts Apache from a copy of its configuration on port
  8080. The cron job of the image is replaced by Laravel's `schedule:work` in its own container.
- Secrets: on the first start the database passwords and Laravel's `APP_KEY` (`base64:` and 32 random bytes) are
  written to `secrets/` (mode 600). The key encrypts the API keys and passwords saved in the settings, so it is
  kept and read on every start. It is not in the container configuration.
- Account: while `login/admin-password.txt` does not exist, the start command creates a random password and writes
  the file (mode 644). On a new install it creates the administrator `admin@pricebuddy.local` (role admin) with it,
  through the app's own `User` model. Later the password of that account (or, if the e-mail was changed, of the
  oldest administrator) is replaced, its remember token is renewed and its sessions are deleted. The file is
  written only after this succeeded. Upstream's way (`APP_USER_EMAIL` / `APP_USER_PASSWORD`) is not used because
  `buddy:init-db` prints that password to the log.
- No sign-up: the Filament panel has only the sign-in page. `/admin/register`, `/register` and the password reset
  page answer 404. The administrator adds users under Users.
- `TRUSTED_PROXIES=127.0.0.1`. Upstream trusts `X-Forwarded-For` from any client (`*`), which lets the sign-in rate
  limit (5 attempts per minute) be bypassed by sending a new address with every attempt (tested, see below).
- `AFFILIATE_ENABLED=false`: upstream adds its own affiliate codes to Amazon and eBay links by default.
- Scrapers refuse private network addresses (`SCRAPER_ALLOW_PRIVATE_HOSTS`, upstream default false, kept).
- Scraper: upstream runs it as root. SeleniumBase copies `chromedriver` into its own package folder
  (`seleniumbase/drivers`) before every browser start, which fails on a read-only file system. Here that folder is
  a tmpfs (with `exec`) that the start command fills with what the image has there: the empty `__init__.py`
  package files and a copy of the image's `/usr/local/bin/chromedriver` (byte-identical to the one in the folder).
  The working folder is `/tmp` (SeleniumBase creates `downloaded_files` there), the page cache and screenshot
  folders are tmpfs, `/dev/shm` is 256 MB, and `tini` stays process 1. It is reachable only from the containers of
  this app.
- Worker and scheduler: the image's stop signal is `SIGWINCH` (Apache's graceful stop), which php ignores. These two
  containers use `stop_signal: SIGTERM`, and bash passes the signal on to php, so they stop at once and a running
  job can finish.
- MySQL runs with `--skip-log-bin` (as upstream's compose file) and `--performance-schema=OFF` (225 MB instead of
  455 MB of memory in the test).
- Health checks: web app `GET /up` (Laravel's health route), worker and scheduler: their php process is alive,
  scraper `GET /health`, MySQL `mysqladmin ping`.

## Results (x86_64)

- Fresh install: all six containers healthy after about 33 s (pull excluded). Web app process uid 1000. The log
  shows the database setup and "created the administrator admin@pricebuddy.local, password in
  login/admin-password.txt". The package's compose file and the tested one are identical (paths aside).
- Sign-in in the browser with the file password: dashboard. `/` redirects to the sign-in page.
- Added products by URL: books.toscrape.com (title, image and price read over HTTP, product page in 2 s), and the
  demo shop pages, also adding a second shop's listing to an existing product (screenshots). The scheduler started
  `buddy:fetch-due` every minute, the worker ran the price jobs.
- Browser scraper (uid 1000, read-only): with the store set to the browser scraper, `buddy:fetch-all` queued the
  job, the worker called the scraper container, Chrome fetched the page (log "Successfully fetched 9018 bytes") and
  the price was saved. A request with `cache=true` wrote its cache file to the tmpfs.
- A product URL on a private address (`http://192.168.1.10/...`) is refused: "The product URL must not point to an
  internal or reserved host".
- Rate limit: 5 wrong passwords, then "Too many login attempts". Three more attempts with a new random
  `X-Forwarded-For` each stayed blocked. For comparison the same test with upstream's `TRUSTED_PROXIES=*`: the
  attempts with a new `X-Forwarded-For` were accepted for checking again ("These credentials do not match"), so the
  limit was bypassed.
- Restart (`docker compose stop` / `start`): data, sign-in and the open browser session kept. Healthy again after
  about 9 s. After the `stop_signal` change the worker and the scheduler stop in less than half a second with exit
  code 0 (before: killed after 10 s, exit code 137).
- Password reset: deleted `login/admin-password.txt` and restarted the web app. The log shows "new password for
  admin@pricebuddy.local in login/admin-password.txt". The new password works, the old one is refused, and the
  browser session that was open before was sent back to the sign-in page.
- No secret in any log: the container logs of all six containers and `storage/logs` contain neither the old nor the
  new password, the database passwords nor the application key, and no environment dump.
- Memory: web app 95 MB, worker 67 MB, scheduler 67 MB, MySQL 225 MB, scraper 50 MB idle (Chrome only runs during
  a browser fetch).
- Requests from the browser to other hosts: fonts.bunny.net (Inter font) and ui-avatars.com (avatar in the account
  menu), both by upstream. Listed in the privacy note.

## Results (aarch64, QEMU emulation)

- All six images are arm64 (`uname -m` in the containers: `aarch64`). Fresh install healthy after about 1.5 to 2
  minutes, database setup 11 s. The scraper container starts and is healthy as uid 1000.
- Sign-in, adding a book from books.toscrape.com (price read over HTTP) and a restart with the data and the
  password file kept: same as on x86_64. The whole app stopped in 3.8 s, the worker and the scheduler with exit
  code 0.
- Browser scraper: not working on ARM, for a reason in the upstream image. Its arm64 variant has no browser: the
  Ubuntu `chromium-browser` package in it is only the transitional package for the Chromium snap, which is not
  installed, and the bundled `chromedriver` cannot run. The same request fails the same way with the image started
  with upstream's defaults, outside this package. Stores that use the HTTP scraper (the default for new shops,
  and the US presets) work. Nine preset stores for Australia, India and South Africa use the
  browser scraper. The app description says that the browser scraper works on x86 NAS models only.
  (`amerkurev/scrapper`, which upstream calls interchangeable, was tried as a replacement on arm64. Under QEMU its
  worker processes crashed at start, so it could not be verified and is not used.)
