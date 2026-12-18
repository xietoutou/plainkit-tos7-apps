# RSSBox 2026.12.11 for TOS 7: test report

Package: `plainkit-rssbox` (x86_64 and aarch64). Image, used unmodified and pulled from Docker Hub for amd64 and
arm64:

- `versun/rssbox:2026.12.11`: the official RSSBox image (GPL-3.0), published by the author, used for the web app
  and the scheduled feed updates.

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the images are pulled, created and started. RSSBox was used from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. The feed in the
screenshots is a made-up demo feed served by a small test server on the same Docker network, which also answered as
a LibreTranslate server with fixed Chinese translations, so no outside content or paid API was used.

## Packaging notes

- Two containers: the web app `plainkit-rssbox` (Django admin site under gunicorn, port 18182 to 8000) and
  `plainkit-rssbox-cron` (the scheduled jobs). No database or Redis container: RSSBox uses SQLite in `data/`.
- Both run as `1000:1000` with all capabilities dropped, `no-new-privileges` and a read-only root file system
  (`/tmp` as tmpfs).
- The image's entrypoint is not used. It runs as root, writes every environment variable into
  `/etc/environment`, waits for Redis, runs `collectstatic` and `makemigrations` inside `/app`, creates the account
  `admin` with the fixed password `rssbox` and starts cron. Instead, the start command:
  - writes `data/.plainkit/plainkit_settings.py` on every start, a settings module that loads upstream's
    `config.settings` and replaces:
    - `SECRET_KEY`: upstream makes a new random one on every start (all sessions end at each restart). Here a
      random key is made on the first start in `data/secrets/secret_key` (mode 600) and kept.
    - `FIELD_ENCRYPTION_KEY`: upstream uses one fixed key that is published in its source, so the "encrypted"
      translation engine API keys can be decrypted by anyone with the database. Here a random Fernet key is made on
      the first start in `data/secrets/field_key` (mode 600). Checked: the stored API key does not decrypt with
      upstream's key, the app reads it with its own.
    - the Redis cache: Django's file cache in `data/cache/`, shared by both containers (RSSBox uses the cache across
      processes for feed output and cache versions).
    - the static files and the compiled Chinese interface translation, which go to `/tmp` (upstream writes them
      into `/app`). The `.mo` file is compiled with `msgfmt` from the image's `.po` file.
    - `TIME_ZONE`, `DEFAULT_TARGET_LANGUAGE`, `LOG_LEVEL` and `RSS_FETCH_USER_AGENT` from `config/settings.env`,
      which is made with defaults (UTC, English, ERROR) on the first start. Only these names are read, empty values
      are skipped and Windows line ends are handled.
  - runs `migrate` (the image ships its migrations, so `makemigrations` is left out),
  - starts gunicorn with one gthread worker and 8 threads (RSSBox runs its background tasks in threads of the web
    process).
- Account: on the first start the administrator is `admin` with a random password, written to
  `login/admin-password.txt` (mode 644). Later starts keep it. Deleting the file and restarting sets a new password
  for `admin` (or, if it was renamed, the oldest administrator) and deletes that account's sessions.
- Scheduled jobs: upstream's image runs them from a root cron table. Here the cron container runs the same commands
  as uid 1000 in a loop that wakes at every 5-minute mark (UTC): feed updates for the 5 min, 15 min, 30 min, hourly,
  daily (01:00) and weekly (Monday 02:00) feeds, the digests at 02:10 for that weekday, and the weekly entry clean-up
  (Monday 03:00). Each job is started as its own process as upstream does; each frequency keeps its own lock file.
- Health checks: web app `GET /login/`, cron: a heartbeat file touched at every wake-up is less than 7 minutes old.

## Results (x86_64)

- Fresh install: both containers healthy after about 10 s (pull excluded). The log shows "created the administrator
  admin, password in login/admin-password.txt". The package's compose file and the tested one are identical (paths
  aside).
- Sign-in in the browser with the file password: the admin dashboard. With the browser language set to Chinese the
  interface is in Chinese (compiled translation works).
- Added a LibreTranslate engine (server URL and API key) and a feed with title and content translation to Chinese
  Simplified through the web forms. Within seconds the feed was fetched, the engine received the API key on every
  request, and all four entries had translated titles and content. The translated RSS, JSON and HTML preview links
  work (screenshots). The feed links open without sign-in, as upstream intends for feed readers. This is stated in
  the app description.
- Scheduled updates: with the feed set to 5 minutes, the cron container updated it at the next 5-minute mark
  ("Successfully updated feeds for frequency: 5 min" and "15 min"). Already translated entries were not sent to the
  engine again. No leftover processes after the jobs ended.
- settings.env with Windows line ends and an extra `SECRET_KEY=` line: time zone, default language and log level
  were applied, `SECRET_KEY` was ignored.
- Restart (`docker compose stop` / `start`): stop in about 1.1 s, healthy again after about 11 s, data, password
  file and browser sessions kept.
- Password reset: after deleting the file, the log shows "new password for admin in login/admin-password.txt". The
  open session was signed out, the old password is refused, the new one works. With `admin` renamed to `boss` and a
  second, non-admin user present, the reset went to `boss`.
- No secret in any log: the logs of both containers contain neither the administrator password nor the keys.
- Memory: web app about 120 MB, cron about 3 MB between runs (a feed update runs Python for its duration).
- The browser loaded nothing from other hosts. The page footer has an update icon that, when clicked, asks
  api.github.com for the latest release (listed in the privacy note). The app itself contacted only the demo feed
  and the demo translation server.

## Results (aarch64, QEMU emulation)

- The image is arm64. Fresh install healthy within about 2 minutes under emulation, the administrator was created,
  the same engine and feed were added in the browser and all four entries were translated within about 10 s.
- Restart: stop in about 1.8 s, healthy again after about 90 s under emulation, data kept.
- Memory: web app about 195 MB under emulation.
