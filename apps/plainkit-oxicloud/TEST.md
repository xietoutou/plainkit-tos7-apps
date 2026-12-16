# OxiCloud 0.10.1 for TOS 7: test report

Package: `plainkit-oxicloud` (x86_64 and aarch64: `diocrafts/oxicloud:0.10.1`, the official image of the OxiCloud
project on Docker Hub for amd64 and arm64, with `postgres:18.7-alpine3.25` and `busybox:1.37.0-musl`). The images
are used unmodified (OxiCloud: MIT).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directories are owned by 1000:1000, then the images are pulled, created and started. OxiCloud was used
from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- Four services, all `user: 1000:1000`, all capabilities dropped, `no-new-privileges`, read-only root file system
  except PostgreSQL: `secrets` (busybox, writes the random database password, JWT secret and admin password,
  `login/admin-password.txt` and `config/public-url.txt` on the first start), `db` (PostgreSQL), the app (port 8086,
  published as 18163) and `setup` (busybox, creates the admin account once).
- The image's entrypoint starts as root to change file owners and then drops to its own user. The package starts
  the `oxicloud` binary directly as uid 1000 with a short start script that reads the secrets, sets
  `OXICLOUD_DB_CONNECTION_STRING`, `OXICLOUD_JWT_SECRET` and `OXICLOUD_BASE_URL` (first line of
  `config/public-url.txt`, checked against `http(s)://host[:port]`, default `http://localhost:18163`).
- First admin: a fresh OxiCloud shows a public setup page until someone creates the first admin. The `setup`
  service calls the same one-time endpoint (`POST /api/setup`) as soon as the app is healthy, with the username
  `admin` and the random password of the login file, then keeps a marker so it never runs again. After that the
  endpoint answers 403 to everyone.
- `OXICLOUD_DISABLE_REGISTRATION=true` (users are added by the admin), `OXICLOUD_AUTH_METHODS=password` (magic
  links need an e-mail server), `OXICLOUD_COOKIE_SECURE=false` (plain HTTP on the LAN),
  `OXICLOUD_DEFAULT_ADMIN_QUOTA_BYTES=0` (the upstream default gives the admin 10 GiB, on a NAS the admin gets no
  quota, new users keep the 10 GiB default), `OXICLOUD_TEMP_DIR` on the data disk (video thumbnails can need a temp
  copy of large files).
- Clipboard on plain HTTP: browsers expose `navigator.clipboard` only over HTTPS or on localhost, so on
  `http://NAS-IP:18163` the "copy link" buttons of shares and app passwords failed with "Could not copy link", and
  the share dialog does not show the link as text. The start script copies the web files (13 MB) to `/tmp`, adds
  `plainkit-clipboard.js` (same origin, allowed by the page's CSP `script-src 'self'`) that provides
  `writeText` with `document.execCommand('copy')` and shows a prompt with the text if that fails, removes the
  precompressed `index.html.br/.gz` and points `OXICLOUD_STATIC_PATH` there. Nothing changes when the page is
  opened over HTTPS.
- Not enabled: OPAQUE (upstream default `off`, its server key can never be rotated) and DPoP (default `off`). The
  admin pages show upstream's advice banners about OPAQUE and a notification sink, these are informational.

## Results

| Test | Result |
|---|---|
| Fresh install: all four containers healthy after about 10 s, app process uid 1000, CapEff 0, NoNewPrivs 1, read-only root, no anonymous volumes | PASS |
| Login file created (username admin, random password, mode 644), secrets mode 600, admin created by the `setup` service (owner role, no quota) | PASS |
| Anonymous: `/api/auth/me`, `/api/files` 401, PROPFIND on `/webdav/`, `/caldav/`, `/carddav/` 401 | PASS |
| `POST /api/setup` after install: 403 "System is already initialized". `POST /api/auth/register`: 403 "Public registration has been disabled". No register link on the login page | PASS |
| Browser login from the LAN IP over HTTP with the file's password: cookies without `Secure`, `/api/auth/me` 200. Wrong password refused | PASS |
| App password created in the profile, WebDAV PROPFIND 207, PUT 201, GET returns the content, CalDAV and CardDAV PROPFIND 207. The account password alone is refused on WebDAV (401, by design) | PASS |
| WebDAV upload shown in the web file list, folders created over WebDAV, thumbnails of JPEG photos in the folder and on the Media page | PASS |
| 8 events over CalDAV and 6 contacts over CardDAV shown in Calendars and Contacts | PASS |
| Public link created for a file, opened without login (200), share link uses the address of `config/public-url.txt` (changed to the LAN IP + restart: new links and DAV help use it) | PASS |
| Copy link button over plain HTTP (not a secure context): "Link copied", the copied text is the share URL | PASS |
| Admin creates user `alice` (201), alice logs in, `/api/admin/users` 403 for her, 10 GB quota | PASS |
| Restart of all containers: setup not run again, login and files kept | PASS |
| Uninstall and reinstall with data kept: same admin, files and shares | PASS |
| Memory: about 55 MB OxiCloud, 45 MB PostgreSQL | PASS |

## Notes for users

- Write the address you open OxiCloud with (for example `http://192.168.1.20:18163`) on the first line of
  `config/public-url.txt` and restart the app, otherwise share links and the DAV help show `localhost`.
- Phones and desktop clients (DAVx5, Thunderbird, iOS and macOS accounts, file managers) log in with an app password
  from My Profile, not with the account password.
- The admin password in `login/admin-password.txt` is only the first one. A password changed in My Profile is not
  written back to the file.
- Files are stored in OxiCloud's own content-addressed format under `storage/` (deduplicated blobs), not as plain
  files. Back up the whole app folder, database included.
