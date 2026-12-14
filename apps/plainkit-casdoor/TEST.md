# Casdoor 4.37.0 for TOS 7: test report

Package: `plainkit-casdoor` (x86_64 and aarch64: `casbin/casdoor:v4.37.0`, the project's own image on Docker Hub
for amd64 and arm64). The image is used unmodified (Casdoor: Apache-2.0).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directories are owned by 1000:1000, then the image is pulled, created and started. Casdoor was opened
from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- One service, `user: 1000:1000` (the image's own user `casdoor`), read-only root filesystem, all capabilities
  dropped, `no-new-privileges`. Port 8000 in the container is published as 18155. The LDAP (389) and RADIUS
  (1812) servers that Casdoor starts inside the container are not published.
- Database: SQLite (Casdoor's `sqlite` driver, `modernc.org/sqlite`) in `data/casdoor.db`, set through Casdoor's
  own environment overrides (`driverName`, `dataSourceName`, `dbName`). No database container is needed.
- `files/` is mounted on `/files`, the folder Casdoor's Local File System storage provider writes to and serves
  under `/files`. `sessions/` is mounted on `/tmp`, where Casdoor keeps its sign-in sessions (beego file
  sessions in `./tmp`), so a restart or an app update signs nobody out (tested). Logs go to the console
  (`logConfig={"adapter":"console"}`), `/logs` is a tmpfs.
- Administrator: without configuration Casdoor 4.x creates `built-in/admin` without a password and lets the first
  visitor choose one on a welcome page. The start script writes `login/admin-password.txt` (mode 644, readable
  with File Manager: organization `built-in`, user `admin`, random password) on the first start and passes the
  password to Casdoor as `initAdminPassword`, which Casdoor only uses when it creates `built-in/admin`.
- Address: Casdoor derives its own address (OIDC issuer, callback and logout links) from the `Host` of the
  request (http for an IP address or a name without dots, https for a name with dots). An optional fixed address
  in `data/base-url.txt` (created with comment lines only) is checked against an `http(s)://host[:port][/path]`
  pattern and passed as Casdoor's `origin` setting; anything else is ignored with a log line.
- Reset: a file named `reset-admin-password` in `login/` makes the start script write a Casdoor init data file
  (`data/.plainkit-reset.json`, mode 600) with `built-in/admin` and the password from the login file, start
  Casdoor once with `initDataFile` (Casdoor deletes and re-creates the user: administrator, not forbidden,
  no two-factor setup), stop it when `/api/health` answers, delete the JSON, clear the sessions folder (everyone
  is signed out) and remove the marker. Other users, organizations and applications are not touched.
- Health check: `wget http://127.0.0.1:8000/api/health` (busybox wget in the image).

## Results

| Test | Result |
|---|---|
| Fresh install, both arches' compose valid (`build.py`, `check.sh`) | PASS |
| Healthy after first start | PASS, 10 s |
| Runs as uid 1000 (`id`: uid=1000(casdoor)), read-only root filesystem | PASS |
| Sign in from the LAN IP with `admin` and the password from the login file (`/api/login`, then the web UI) | PASS |
| Wrong password and the old default `123` refused | PASS |
| Password stored as bcrypt (organization `built-in` uses `bcrypt`) | PASS |
| Sign-up into the organization `built-in` refused | PASS |
| New organization, application (with callback URL) and user created by the admin | PASS |
| OpenID Connect authorization code flow for the new user: code, token exchange (access, ID and refresh token), `/api/userinfo` | PASS |
| ID token and discovery document use the LAN address (`iss=http://<LAN-IP>:18155`) | PASS |
| Fixed address `http://nas.local:18155` in `data/base-url.txt` used as issuer, invalid line ignored with a log line, removed again: back to the browser address | PASS |
| Uninstall keeping data, reinstall: healthy, admin session still valid, users and applications kept | PASS, 10 s |
| Local File System storage provider (domain `http://<LAN-IP>:18155`): upload stored in `files/avatar/...`, served 200 image/png | PASS |
| Reset: admin changed its password, reset marker, restart: changed password refused, file password works, account is admin and not forbidden, old admin session signed out, other users and organizations kept, JSON and marker removed | PASS |
| No anonymous volumes | PASS (0) |
| Memory | ~48 MB |

## Notes for reviewers

- The web UI loads the Casdoor logo, the favicon and the default avatars from `cdn.casbin.org` (Casdoor's
  `staticBaseUrl`); without internet access these images are missing, sign-in still works.
- With an empty domain, a Local File System storage provider returns links like `https:/files/...` (upstream
  behaviour), so the description tells users to enter `http://NAS-IP:18155` as the provider's domain.
- Casdoor runs in the image's default `runmode = dev` (as the upstream Docker image does), which also serves the
  API documentation under `/swagger`.
- E-mail and SMS codes need an e-mail or SMS provider under Identity / Providers; nothing is sent until one is
  added.
