# Pydio Cells 4.4.19 for TOS 7: test report

Package: `plainkit-cells` (x86_64 and aarch64: `pydio/cells:4.4.19`, the image published by Pydio on Docker Hub
for both, `mariadb:11.8.10-noble` and `busybox:1.37.0-musl`). The images are used unmodified (Pydio Cells Home
Edition: AGPL-3.0).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directories are owned by 1000:1000, then the images are pulled, created and started. The site was opened
from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- Three containers, all as `user: 1000:1000`:
  - `-secrets` (busybox, read-only, no capabilities): creates the database passwords (owner-only) and
    `login/admin-password.txt` with the user `admin` and a random 20-character password (mode 644, readable with
    File Manager), then waits.
  - `-db` (MariaDB 11.8): database `cells`, utf8mb4, `max_connections` 300 (Cells opens many connections).
  - the app: read-only root filesystem, all capabilities dropped, `no-new-privileges`, `/tmp` as tmpfs,
    `HOME=/tmp`. Everything Cells writes (`CELLS_WORKING_DIR`) is in the `data` volume.
- The image's entrypoint starts `cells configure` when Cells is not configured: a browser wizard on port 8080
  that any first visitor on the network could complete, or a terminal prompt. Instead the package's start script
  checks `cells admin config check` and, on the first start, runs the documented unattended install:
  `cells configure --exit_after_install` with `CELLS_INSTALL_YAML` pointing to a YAML file in `/tmp` with the
  database settings (password from the secrets volume) and the administrator from the login file. The YAML file
  is removed afterwards. Then `cells start` runs.
- Plain HTTP: `CELLS_SITE_BIND=0.0.0.0:8080` and `CELLS_SITE_NO_TLS=true` (Cells' own options), published as
  18145. No external URL is set, so Cells uses the address the browser used, and public links point to it.
- Password reset: a file `reset-admin-password` in the login folder makes the next start run
  `cells admin user set-pwd` for the user named in the file once the services answer (tried every 10 s for up to
  10 minutes), then the marker is removed. `set-pwd` talks to the running services, so it cannot run before
  `cells start`.
- Outbound connections: none seen in the browser.

## Results

- Fresh install: the installer log shows the YAML file loaded, the admin user, the default workspaces (Personal
  Files, Common Files) and roles created, then `PlainKit: installed Pydio Cells with the administrator admin ...`.
  The app was healthy about 15 s after the database. It runs as uid 1000. Version: Pydio Cells Home Edition 4.4.19.
- Over plain HTTP from another machine (`isSecureContext` false): the login page loads, login with `admin` and the
  file password opens the home page with the welcome tour. No console errors.
- Upload: a text file and a PNG picture were uploaded into Personal Files through the upload dialog ("browse
  files", then Start). Both are listed with size and type, the picture with its dimensions and a thumbnail, and
  the activity feed shows them. In the data volume the files are stored by their internal ID
  (`data/personal/<uuid>`).
- Public link: a link for the text file was created (`/a/share/link` with the user's session, as the web client
  does). Opened in a new browser without signing in, it shows the file's content with a Download button, and the
  activity feed records "Public access".
- Without signing in: `/a/user`, `/a/workspace`, `/a/config/ctl` and `POST /a/user` answer 401, `/io/` 403, a file
  path under `/io/` 404. A login through `/a/frontend/session` with a wrong password answers 401.
- Password change (user menu, My Account, Change Password): the new password works for login.
- Reset file: about a minute after the restart the log shows `PlainKit: the password of admin was reset to the one
  in login/admin-password.txt`, the marker is removed, the file password works and the changed one is refused
  (401).
- Reinstall (containers removed and created again with the same data): no new install, the files, the public link
  and the activity are kept.
- Memory: about 900 MB for Cells (it runs all its services in one process) and 150 MB for MariaDB. After the
  install `db` is about 170 MB and `data` a few MB.

Screenshots (1366x860): `01-files.png` (Personal Files with the uploaded files), `02-public.png` (the public link
as a visitor), `03-home.png` (home page after login).
