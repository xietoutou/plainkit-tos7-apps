# Diarum 0.10.5 for TOS 7: test report

Package: `plainkit-diarum` (x86_64 and aarch64: `songtianlun/diarum:v0.10.5`, the official Diarum image published
by the project on Docker Hub for amd64 and arm64, with `nginxinc/nginx-unprivileged:1.31.7-alpine3.24`). The images
are used unmodified (Diarum: Apache-2.0).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the images are pulled, created and started. Diarum was used from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. The diary entries and
the garden picture in the screenshots were made for the test.

## Packaging notes

- Both containers run as `1000:1000` with a read-only root file system (`/tmp` is a tmpfs), drop all capabilities
  and set `no-new-privileges`. Only nginx is published (port 18172), the Diarum port 8090 stays on the internal
  network. Diarum keeps its SQLite databases, media, vectors and audit logs in `data/`.
- First account: upstream lets anyone register, and the first account becomes the administrator, so whoever opens
  the page first would own the instance. Before nginx opens the port, its start script registers `admin` with a
  random password directly at the app (`POST /api/v1/auth/register`, busybox wget) and writes it to
  `login/admin-password.txt` (mode 644). It does nothing once the file exists. If the file is deleted, the next
  start tries again, the app refuses the existing user name and no account is created (tested).
- Sign-up: Diarum has no setting for it, so nginx answers `POST /api/v1/auth/register` with 403 and a JSON message
  unless `config/registration.txt` (created with `off`) says `on`. Read at start, so a restart applies a change.
- Analytics: the upstream `app.html` loads Google Analytics (gtag) and the developer's Plausible counter on every
  page, with no setting to turn them off. nginx `sub_filter` replaces the two script addresses in HTML responses
  with an empty `data:` script (`Accept-Encoding` is cleared towards the app so the filter sees plain text). The
  image itself is unchanged: the app port still serves the original page, the published port serves it without
  the two counters.
- nginx passes `X-Real-IP` and `X-Forwarded-For` (overwritten with the client address), so the audit log records
  the real client IP. Request bodies up to 2 GB are streamed to the app (`proxy_request_buffering off`), videos
  are limited to 200 MB by the app.
- Health checks: `GET /api/version` on the app and through nginx.

## Results (x86_64)

- Fresh install: both containers healthy in 10 s, `login/admin-password.txt` written before the port opened.
  Processes: uid 1000.
- Sign-in as admin (by user name and by email) with the file password 200, wrong password 401.
- Sign-up: refused with 403 and the message while `off`. `on` plus restart: a new user registers (role user) and
  signs in. Back to `off`: refused again. The password file is untouched.
- HTML from `/`, `/login` and `/diary/<date>` through port 18172 contains neither googletagmanager nor plausible,
  the direct app response still does (image unchanged).
- Browser: wrote two entries with headings and lists, mood and weather, saved with Ctrl+S and auto-save, uploaded
  a PNG: all there after reload. Search for a word finds both entries, the media library lists the picture, Days,
  Settings and the admin console (users, audit log, overview) open.
- Isolation: the second user sees an empty page for the same day, not the admin's entry.
- Audit log: API calls recorded with the browser machine's IP, not the proxy's.
- Restart, kill (`docker kill` + start) and reinstall (`down` + `up`, data kept): healthy in 6 s each time, sign-in
  works, sign-up still 403, the password file is unchanged, entries, media and both users are kept.
- Memory: app about 10 MB, nginx under 3 MB.
- No browser requests left the NAS on the login, diary, search, media, days, settings and admin pages (the
  emoji pictures are served by the app).

## aarch64

The arm64 images were installed with the same package under QEMU user emulation on the same host, because no arm64
NAS was available.

- Both images resolved to arm64 (`uname -m` aarch64 in the container). Healthy after 10 s,
  `login/admin-password.txt` written.
- Sign-in 200, sign-up 403, no analytics addresses in the HTML. In the browser: two entries with mood, weather and
  an uploaded picture, search finds both, admin console opens, no outside requests.

## Outside services

- With the package: none by default (the two analytics counters are removed).
- Only when set up by a user or administrator: the AI provider with the user's own key (entry text for the
  assistant and its search vectors), the user's Chevereto host, S3 storage for archives and backups, incoming Memos
  webhooks, China mainland holiday data from cdn.jsdelivr.net when holidays are turned on in the admin console.
  Exporting an entry as a picture fetches its external images through the server (public addresses only).

## Notes for users

- Sign in as `admin` with the password from `login/admin-password.txt`. Diarum has no function to change a
  password, so keep that file or store the password elsewhere.
- To let others create their own private diary, write `on` into `config/registration.txt`, restart, and write
  `off` again when they have registered.
