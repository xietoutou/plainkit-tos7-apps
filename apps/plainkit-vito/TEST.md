# Vito 4.3.0 for TOS 7: test report

Package: `plainkit-vito` (x86_64 only). Images, used unmodified and pulled from Docker Hub:
`vitodeploy/vito:4.3.0` (the project's own image, amd64; the project publishes ARM separately under another tag,
Vito: AGPL-3.0), `valkey/valkey:9.2.2-alpine3.25` (BSD-3-Clause) and `alpine:3.25.0`.

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the images are pulled, the containers are created and started. Vito
was used from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. The server
that Vito managed in the test was a throw-away `ubuntu:24.04` container with OpenSSH on the same Docker network. All
names, addresses and files in the tests and screenshots were made up for this test.

## Packaging notes

- Four containers, all `1000:1000`, all capabilities dropped, `no-new-privileges`, read-only root file system:
  - `plainkit-vito-secrets` creates the application key, the Valkey password and the WebSocket secret in
    `secrets/` (owner-only) on the first start, then idles.
  - `plainkit-vito-redis` (Valkey with a password and append-only file): sessions, cache and the job queue.
  - `plainkit-vito-init` (Vito image) creates the SQLite database and Vito's SSH key pair on the first start
    (`storage/ssh-private.pem` owner-only, `ssh-public.key`), runs the migrations at every start, applies the
    login file, downloads the code editor once (see below), then idles.
  - `plainkit-vito` (Vito image, port 8080 published as 18225): supervisord runs PHP-FPM, nginx, the Horizon queue
    worker, Vito's WebSocket server and the scheduler (`php artisan schedule:work` in place of upstream's root
    cron). Logs of the worker, the WebSocket server and the scheduler are capped at 3 x 10 MB, the app log rotates
    daily.
- Vito builds the address of its live updates and of the server console from `APP_URL`. A NAS has no fixed name, so
  nginx writes the address the page was opened with into the answers of the two token requests
  (`/events/token`, `/servers/<id>/console/token`) and lets a WebSocket in only when its Origin is that same
  address (other origins and none: 403). `APP_URL` is `http://localhost:18225`, used for links that Vito writes
  outside a page (notifications).
- Log viewer (Admin, Vito Logs): its API accepts calls only from `APP_URL`, so from a LAN address it answered
  401 and showed nothing. nginx now passes `APP_URL` on as Referer for `/logs/api/` calls whose Referer is the
  address the page was opened with. The image also ships an older copy of the viewer's files (the page said
  "Front-end assets are outdated"), so they are copied from `vendor/` into a tmpfs at start.
- Third-party hosts: the pages linked fonts from fonts.bunny.net (Vito and Horizon), removed by nginx. The code
  editor (Monaco 0.55.1, used for scripts, configuration and environment files) was loaded from cdn.jsdelivr.net.
  The helper downloads that exact package once from registry.npmjs.org, checks its SHA-512 (the npm integrity
  value) and stores `min/vs` (16 MB) in `storage/pk-monaco/`. nginx serves it and changes the one script that
  names the CDN. If the download fails the page stays as upstream (tested) and the download is tried again at the
  next start.
- Plugins: Vito installs them into `app/Vito/Plugins` (in the code, not in `storage/` even upstream, so they were
  lost when the container was recreated). That folder is the volume `plugins/`.
- Login file `login/admin-password.txt` (644, Email `admin@example.com`, random password). When the file changes,
  the helper sets the password (bcrypt), makes the account an administrator (creating it with its default project
  if needed), renews its remember-me token and turns off its two-factor sign-in.
- E-mail: `MAIL_MAILER=log` (upstream's default is an SMTP server at mailgun.org without credentials). Vito has no
  mail settings in its pages, so notifications go to Slack, Discord or Telegram channels. Everything else is
  upstream's default.

## Results (x86_64)

| Test | Result |
|---|---|
| Fresh install: all four containers healthy about 25 s after creation (images already pulled), key pair created, migrations run, login file applied, code editor downloaded and checked. uid 1000, CapEff 0, NoNewPrivs 1 in all processes (supervisord, PHP-FPM, nginx, Horizon with 3 workers, WebSocket server, scheduler). `secrets/`, the database and the private key are owner-only | PASS |
| Sign-in with the login file works in the browser from the LAN IP, a wrong password is refused, anonymous visitors are sent to the sign-in page, `/logs/api/` answers anonymous calls with a redirect to sign-in, `/.env` 403 | PASS |
| Live updates: the WebSocket is opened at the LAN address and receives Vito's events. Origin check: no Origin 403, foreign Origin 403, same Origin passes | PASS |
| The browser contacts only the app's host on the pages tried (servers, server pages, console, scripts with the code editor, settings, admin, Horizon, log viewer); the only exception is api.github.com when the Available tab of Admin, Plugins is opened (the plugin list) | PASS |
| Create server (Custom provider, ubuntu_24, test container as target): Vito's key signs in over SSH, the server is created and the installation job runs in the queue with its logs written to `storage/app/server-logs/`. It stopped at "create user" because the test container has no `sudo` (a real server has it) | PASS |
| Server console: token answer carries the LAN address, the terminal WebSocket connects, commands typed in the browser run on the server and print their output | PASS |
| Scripts: a script written in the code editor (served by the app, syntax highlighting) is saved | PASS |
| Plugins: Laravel Octane plugin installed from the Available tab into `plugins/`, enabled, still installed and enabled after compose down and up, the app starts without errors with it | PASS |
| Log viewer and Horizon dashboard open and show data | PASS |
| Restart of the whole app: answering again after about 12 s, session kept, nothing applied again | PASS |
| Password changed in the file, restart: the new password works, the old one is refused and the session opened before is signed out | PASS |
| A different address in the file: that administrator is created and can sign in | PASS |
| Invalid login file (password too short): the helper stops with the message. Login file deleted: a new one with a new random password is written and applied, sign-in with it works | PASS |
| No password, application key, Valkey password or WebSocket secret in the container logs or Vito's log files | PASS |
| `docker kill` then start: Vito answering after 6 s, Valkey after 0.6 s (Vito reconnects, Horizon running). All containers started at once (as after a NAS restart): answering after 6 s, all healthy. Compose down and up: answering after 28 s, data and plugin there. `docker stop` 4.2 s (Vito, supervisord stops the workers), 0.3 to 0.4 s (others), all exit 0 | PASS |
| Connections: during a 150 s watch (scheduler runs every minute) only the connections to Valkey and the incoming browser connections. Vito connects to servers and providers only when they are added, to github.com for plugins | PASS |
| Memory: Vito about 480 MB (nine PHP processes, as upstream), Valkey 11 MB, helpers under 3 MB. Image: 329 MB download, 963 MB unpacked | PASS |

## Screenshots

`screenshots/`: 01 Create server with Vito's public key command, 02 the server console in the browser, 03 a script in
the code editor, 04 the script list, 05 the plugins available from Admin, Plugins, 06 the Horizon queue dashboard,
07 the sign-in page.
