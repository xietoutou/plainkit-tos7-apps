# Libredesk 2.10.0 for TOS 7: test report

Package: `plainkit-libredesk` (x86_64 and aarch64). Images: `libredesk/libredesk:v2.10.0` (the upstream project's
official multi-arch image on Docker Hub, unmodified), `postgres:16.16-alpine3.25`, `redis:8.12.2`, `alpine:3.25.0`
(Docker official images) and `nginxinc/nginx-unprivileged:1.31.7-alpine3.24` (NGINX's official unprivileged image).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directory is owned by 1000:1000, then the images are pulled, created and started. The web app was opened
from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- Five containers, all `user: 1000:1000`:
  - `plainkit-libredesk-secrets` (alpine, read-only, all capabilities dropped): on the first start writes the
    database password, the Redis password and the encryption key to `secrets/` (umask 077), and a random password
    for the built-in `System` admin user to `login/admin-password.txt` (mode 644, readable with File Manager). The
    password meets Libredesk's rule (10 to 72 characters with upper and lower case, a digit and a symbol). Then it idles.
  - `plainkit-libredesk-db` (PostgreSQL 16): password from `POSTGRES_PASSWORD_FILE`, healthcheck `pg_isready`.
  - `plainkit-libredesk-redis` (Redis 8): `--requirepass` from the secret file, append-only file in `redis/`.
  - `plainkit-libredesk`: read-only root filesystem, all capabilities dropped, `no-new-privileges`, `/tmp` as tmpfs.
    Settings come from `LIBREDESK_*` environment variables (upstream's documented override, `__` for nested keys),
    so no config file is written. A short wrapper exports the passwords and key from the files, runs
    `--install --idempotent-install` (creates the schema and the System user on the first start only) and
    `--upgrade`, then starts the server. `app.check_updates=false`. Uploads use the local file store in `uploads/`.
    Healthcheck: `wget http://127.0.0.1:9000/health`.
  - `plainkit-libredesk-web` (nginx-unprivileged, read-only, all capabilities dropped): the only published port
    (18108). It proxies everything to the app, including WebSockets.
- Why the small nginx front: Libredesk's agent WebSocket (live updates of the inbox) accepts the `Origin` header only
  when it is `https://...` or `localhost`. On a NAS opened as `http://192.168.x.x:18108` the browser sends an http
  origin, the socket is refused and the agent screen stays on "Connecting...". The proxy rewrites the Origin header
  from `http://HOST` to `https://HOST` only when it names exactly the host the browser requested (a `map` on
  Origin and Host). Every other origin is passed through unchanged and is still refused by Libredesk. Checked with
  curl against the WebSocket endpoint with a valid session cookie:
  - same origin `http://<LAN-IP>:18108`: `101 Switching Protocols`
  - `http://evil.example`: 403
  - `https://evil.example`: 403
  - same IP but another port (`http://<LAN-IP>:18999`): 403
  - no session cookie: 401
  The proxy also passes the visitor's address as `X-Client-IP`. Conversations show the real client IP.
- Memory after the tests: about 68 MB for Libredesk, 52 MB for PostgreSQL, 9 MB for Redis and 2 MB for nginx.

## Results

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` (both architectures) | check passed |
| Start-up | all containers healthy about 10 seconds after start; `id` in the app container is `uid=1000 gid=1000`; writing to the root filesystem fails, `uploads/` is writable; all data files are owned by 1000; no warnings in the log |
| Sign-in | the sign-in page opens (screenshot 01); `System` with the password from `login/admin-password.txt` signs in; a wrong password is refused |
| Live chat inbox | created a Live chat inbox in Admin > Inboxes through the UI and copied its embed snippet |
| Chat widget | put the snippet on a test page served from another LAN address; the launcher opens the widget, a visitor starts a conversation and sends a message |
| Real-time | the message appears in the agent's Unassigned list without reloading; the agent's reply appears in the visitor's widget without reloading (screenshots 02, 03); the conversation shows the visitor's real IP |
| Teammates | created agent "Mali" with the Agent role, set a password in the agent's edit page (no mail server needed), signed in as Mali in a second browser: the inbox opens and there is no Admin menu |
| Uninstall + reinstall (data kept) | both test conversations, the inbox and the agent are still there (screenshot 04); the second start skips the install and the password file is not changed |
| Outbound requests | none seen from the server or the browser during the tests (update check off, no CDN fonts or analytics) |

## Notes for users and reviewers

- The description (`important`) explains:
  - signing in with the email `System` and the password from `login/admin-password.txt`;
  - setting Root URL in Admin > Workspace > General to `http://NAS-IP:18108` first (the default is
    `http://localhost:9000`, and the embed snippet and email links use it);
  - adding teammates and giving them a password from the agent's edit page when there is no mail server;
  - that email inboxes need the user's own IMAP/SMTP (or Google/Microsoft) account, and WhatsApp a public HTTPS URL;
  - that the widget works on LAN pages, and that embedding it on a public website needs Libredesk on an HTTPS
    address, because browsers block public pages from loading resources from private network addresses;
  - plain http on the LAN with live updates through the included proxy, and VPN or HTTPS reverse proxy for
    internet access;
  - update check off.
- Data: `DockerAppData/plainkit-libredesk` (`db`, `redis`, `uploads`, `secrets`, `login`).
- License: AGPL-3.0. The icon is the upstream Libredesk mark (`static/public/launcher-logo-black.png`) traced to SVG
  without changes to its shapes or colours.
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## Package revision 2.10.0.1

Redis is started with `--ignore-warnings ARM64-COW-BUG`. On arm64 it tests the kernel for an old copy-on-write
bug at start and exits when the test fails, which stops the app (seen in the aarch64 review of another
PlainKit package). Test with the Redis image as uid 1000, read-only, under QEMU for arm64: without the option it
exits with code 1 at start, with it it runs and accepts connections. On amd64 the option changes nothing.
Nothing else in the package changed.
