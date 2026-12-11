# TREK 5.3.0 for TOS 7: test report

Package: `plainkit-trek` (x86_64 and aarch64). Image: `mauriceboe/trek:5.3.0`, the upstream project's official
multi-arch image on Docker Hub, unmodified.

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directory is owned by 1000:1000, then the image is pulled, created and started. The site was opened
from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- One container, `user: 1000:1000`, read-only root filesystem, all capabilities dropped, `no-new-privileges`,
  `/tmp` as tmpfs. The image's start script has a branch for running as a normal user (it skips its own
  `chown`/`setpriv` step), and the log shows `User: uid=1000 gid=1000`.
- Admin account: upstream creates `admin@trek.local` with a random password on the very first start and prints it
  only in the container log, then forces a password change at the first sign-in. Because NAS users rarely read
  container logs, the start command first writes a random password to `login/admin-password.txt` (once, mode
  644, readable with File Manager) and passes it as `ADMIN_EMAIL`/`ADMIN_PASSWORD`, which upstream supports for
  the first start. These are only set while the database does not exist yet, so later starts do not print
  upstream's "already exists, ignored" warning. The forced password change still applies.
- Self-registration: upstream allows anyone who can open the page to register an account by default (confirmed
  with `POST /api/auth/register` returning a session). On the first start a small one-time step uses the image's
  own `better-sqlite3` module to store `password_registration=false` and `allow_registration=false` in
  `app_settings` once the database and the admin exist, then writes a marker file so it never runs again. The
  admin can switch Password Registration back on in the admin settings, and invite links work on a closed
  instance (upstream behaviour).
- `COOKIE_SECURE=false`: upstream's own documented escape hatch. Without it, sign-in over plain http fails
  ("Login won't stick over HTTP", seen in testing), and NAS apps are opened over http on the LAN. The description
  recommends a VPN or an HTTPS reverse proxy for internet access.
- `TREK_SERVICES=off`: the install does not register its own key with the TREK services; place search then uses
  upstream's shared pool. The privacy note in the description covers the remaining outbound requests.
- Healthcheck: `wget -qO- http://127.0.0.1:3000/api/health` (as upstream).
- Memory after the tests: about 480 MB.

## Results

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` (both architectures) | check passed |
| Start-up | healthy after about 15 seconds; `id -u` in the container is 1000, all data files are owned by 1000 |
| First sign-in | `admin@trek.local` with the password from `login/admin-password.txt`; TREK asks for a new password (screenshot 01) and then opens the dashboard |
| Registration closed | `POST /api/auth/register` returns 403 "Password registration is disabled" (before the change it created an account) |
| Trip planning | created a trip, added a place with address and notes, assigned it to Day 1, uploaded a PDF to the trip files (all API calls 201); the dashboard shows the trip (screenshot 02) |
| Uninstall + reinstall (data kept) | the admin signs in with the changed password; the trip, the place on Day 1 and the uploaded PDF (downloads with 200) are unchanged; the map and place photo load (screenshot 03); registration stays closed; no admin warning in the log |

## Notes for users and reviewers

- The description (`important`) explains:
  - signing in with `admin@trek.local` and the password in `login/admin-password.txt`, and the forced change;
  - that self-registration is off and how to add people (Admin > Users, invite links) or turn it back on;
  - plain http on the LAN, and VPN or HTTPS reverse proxy for internet access;
  - privacy: place search uses the TREK Places service, and map tiles, exchange rates and place photos come from
    public internet services.
- Data: `DockerAppData/plainkit-trek` (`data`, `uploads`, `login`).
- Trademark: TREK's TRADEMARKS.md allows keeping the TREK name and logo when redistributing an unmodified official
  release, with changes limited to switching built-in features on or off. This package runs the unmodified
  official image, uses the unmodified upstream icon, and says it is an unofficial package not affiliated with TREK.
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues
