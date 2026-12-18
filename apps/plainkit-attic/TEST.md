# Attic 2.8.1 for TOS 7: test report

Package: `plainkit-attic` (x86_64 and aarch64: `lmmendes/attic:2.8.1`, the official Attic image published by the
project on Docker Hub for amd64 and arm64, with `postgres:17.12-alpine3.25`, `alpine:3.25.0` and
`nginxinc/nginx-unprivileged:1.31.7-alpine3.24`). The images are used unmodified (Attic: MIT).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the images are pulled, created and started. Attic was used from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. The items, places and the
simple drawn photos in the screenshots were made for the test.

## Packaging notes

- All four containers run as `1000:1000` with a read-only root file system where the image allows it (`/tmp` is a
  tmpfs), drop all capabilities and set `no-new-privileges`. Only nginx is published (port 18173). Attic (8080) and
  PostgreSQL (5432) stay on the internal network.
- Secrets: a small `alpine` service creates the database password, the session secret and the first admin password
  on the first start (32 random bytes each, admin password `At-<18 hex>-9`), writes the admin sign-in to
  `login/admin-password.txt` (mode 644) and then idles. Attic reads the secrets from files in its start script.
  Upstream defaults to `admin` / `admin`, which is never used here.
- Attic creates the admin account only while the database has no users (`bootstrapAdmin`), so a password changed
  under Profile, Account stays changed after restarts.
- Uploaded files: upstream serves `/files/` without sign-in and lists the upload folders, so anybody on the network
  could browse every invoice and photo. nginx checks each `/files/` request with `auth_request` against
  `GET /api/me` (session cookie or API key) and answers folder addresses (ending in `/`) with 404.
- Attic builds file addresses from `ATTIC_BASE_URL`. The package sets a fixed internal name and nginx rewrites
  `http://attic.internal/files/` to `/files/` in JSON answers (`sub_filter`, `Accept-Encoding` cleared towards the
  app), so photos load at whatever address the NAS is opened with. Single sign-on, S3 storage and the no-login
  mode are turned off.
- `config/api-keys.txt` (created empty): only the six key names of the import sources are read, values must match
  `[A-Za-z0-9._-]*`, anything else in the file is ignored.
- nginx passes `X-Real-IP` and `X-Forwarded-For` (overwritten with the client address). Bodies up to 80 MB pass,
  the app limits files to 50 MB.
- Health checks: `pg_isready`, `GET /health` on the app and through nginx.

## Results (x86_64)

- Fresh install: all containers healthy in about 10 s, `login/admin-password.txt` written. Processes: uid 1000.
- Sign-in with `admin@attic.local` and the file password 200. `admin` / `admin` 401. `/api/me` without a session
  401, with it 200. API without a session 401.
- Files: upload through the API and the browser. The answer holds `/files/<id>/<name>`. Without a session 401,
  signed in 200 with identical bytes. `/files/` and an upload folder 404 with and without a session.
- Browser: 7 places (nested rooms, shelves, boxes), 5 categories and 5 items with prices, purchase dates and main
  photos. Dashboard (total value, recent items), item list with photos, item page, file upload on the item page,
  places, users. All photos load at the LAN address.
- Users: the admin added a member under Users, Add person. The member signs in, sees the shared inventory and has no
  Users page or Add person button.
- `config/api-keys.txt` with `ATTIC_TMDB_API_KEY = abc123DEF.x-y` (CRLF line end), an unknown name and a value with
  `;` and a space: only the TMDB key reached the app (the TMDB plugins log `api_key_set:true`), the other two
  lines were ignored.
- Restart, kill (`docker kill` + start) and reinstall (`down` + `up`, data kept): healthy in 4-6 s each time, admin
  and member sign in, items and uploads kept, secrets and the password file unchanged.
- Memory: app about 8 MB, PostgreSQL about 25 MB, nginx under 3 MB.
- No browser requests left the NAS on the sign-in, dashboard, items, item, places and users pages.

## aarch64

The arm64 images were installed with the same package under QEMU user emulation on the same host, because no arm64
NAS was available.

- All four images resolved to arm64 (`uname -m` aarch64 in the app and database containers). Healthy after 10 s,
  `login/admin-password.txt` written.
- Sign-in 200, `admin` / `admin` 401, `/api/me` 401/200, `/files/` 404. Upload: file 401 without and 200 with a
  session, identical bytes.

## Outside services

- With the package: none by default.
- Imports, only when a user searches an import source: the search text goes to Google Books (works without a key),
  TMDB, BoardGameGeek, IGDB or Rebrickable (with the keys from `config/api-keys.txt`) and the chosen cover is
  downloaded.
- The API documentation page `/api/docs` loads Swagger UI from unpkg.com when opened.

## Notes for users

- Sign in with `admin@attic.local` and the password from `login/admin-password.txt`, then change it under
  Profile, Account. The file keeps the first password.
- There is no public sign-up. The admin adds family members under Users, Add person.
- Optional import keys go into `config/api-keys.txt` as `NAME=value` lines, then restart the app.
