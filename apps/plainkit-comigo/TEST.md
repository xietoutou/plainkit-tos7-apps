# Comigo 1.3.9 for TOS 7: test report

Package: `plainkit-comigo` (x86_64 and aarch64). Images, used unmodified and pulled from Docker Hub for amd64 and
arm64:

- `yumenaka/comigo:v1.3.9`: the official Comigo image (MIT), published by the author.
- `nginxinc/nginx-unprivileged:1.31.7-alpine3.24`: NGINX's official unprivileged image, in front of Comigo.

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the images are pulled, created and started. Comigo was used from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. The four comics in the
screenshots were drawn for the test with a script (simple shapes and page numbers), so no copyrighted content was
used.

## Packaging notes

- Two containers: `plainkit-comigo` (the Comigo program) and `plainkit-comigo-web` (nginx, port 18183 to 8080).
  Comigo has no port on the NAS.
- Both run as `1000:1000` with all capabilities dropped, `no-new-privileges` and a read-only root file system
  (`/tmp` as tmpfs). The Comigo image runs as root by default; nothing in it needs root.
- Sign-in: upstream starts without a password, so anyone who can reach the page can read, upload and change the
  settings (including remote access through Tailscale Funnel). Comigo turns sign-in on as soon as a user and a
  password are in `config.toml`. The start command:
  - on the first start (and whenever `login/admin-password.txt` is missing) writes `Username = 'admin'` (or the
    user already in `config.toml`) and a new random password at the top of `config.toml` and into
    `login/admin-password.txt`. Comigo signs its login tokens with the user and password, so a new password ends all
    sessions.
  - when `config.toml` has no user or no password at a start, writes back the sign-in from the file. Upstream's
    settings page has a "Delete" button for the configuration file and lets the administrator clear the user. Both
    would otherwise make the next start run without sign-in.
  - leaves a password that was changed on the settings page as it is.
- nginx passes everything to Comigo (WebSocket included, request bodies streamed, up to Comigo's own 5000 MB upload
  limit) except `/get.sh` and `/yumenaka/`. Comigo serves these without sign-in for its install script. They fetch
  any path on github.com, api.github.com and `*.githubusercontent.com` for whoever asks (also through a `?u=`
  parameter), which made the NAS an open GitHub proxy. Here they return 404.
- Comigo listens on 18183 inside the network (`COMIGO_PORT`), the same number as on the NAS. The reading link and
  QR code on the settings page are built from Comigo's own port, so with the NAS address entered as Host they are
  right (checked: `http://192.168.1.20:18183/`, screenshot 4). A port saved in the settings does not override it
  (tested with `Port = 1234` in `config.toml`).
- `TMPDIR=/config/tmp` (emptied at each start): Go writes uploads larger than 32 MB to the temporary folder, which
  would otherwise be the in-memory `/tmp`.
- Health checks: Comigo `GET /healthz`, nginx `GET /healthz` through the proxy.

## Results (x86_64)

- Fresh install: both containers healthy after about 10 s (pull excluded). The log shows "new password for admin
  in login/admin-password.txt". The package's compose file and the tested one are identical (paths aside).
- Without sign-in: `/` redirects to `/login`, the API answers 401, an upload without sign-in answers 401. `/info`
  reports `requiresAuth: true`. `/yumenaka/...`, `/yumenaka/x?u=...` and `/get.sh` answer 404.
- Sign-in with the file password, then the bookshelf with the four demo books after Rescan in the settings. The
  books open in page mode (arrow keys, page 3 of 8, screenshot) and in scroll mode (all 8 pages loaded). The
  WebSocket `/api/ws` connects through nginx. No console errors.
- Upload through the upload API into `/data`: the book appears in `books/` and on the shelf.
- Settings saved on the settings page (automatic rescan interval) are written to `config.toml` as top-level keys,
  with the user and password kept.
- Password reset: after deleting the file and restarting, the log shows "new password for admin in
  login/admin-password.txt". The open session was signed out, the old password is refused, the new one works.
- Password changed on the settings page (user `reader1`): kept after a restart, the file's old password refused.
  Sign-in switched off on the settings page (empty user): off until the restart. After it the log shows "config.toml
  had no user or password, restored the sign-in of admin from login/admin-password.txt" and sign-in is required
  again with the file's password. After "Delete" in the profile management (config.toml removed), the next start
  restored it the same way.
- Restart (`docker compose stop` / `start`): stop in about 1.3 s, healthy again after about 12 s, books, settings and
  password file kept.
- No secret in any log: the logs of both containers contain no password.
- Memory: Comigo about 18 MB idle, nginx about 3 MB.
- The browser loaded nothing from other hosts (sign-in, shelf, reading, settings). The settings page has a "Check
  for updates" button that makes Comigo ask api.github.com (listed in the privacy note). The manual page only links
  to GitHub.

## Results (aarch64, QEMU emulation)

- Both images are arm64 (`uname -m` in the Comigo container: `aarch64`). Fresh install healthy after about 10 s.
  Sign-in required, GitHub proxy paths 404, sign-in with the file password, the demo books read in page mode
  (page 3 of 8) and scroll mode (8 pages loaded), WebSocket connected, no console errors.
- Restart: stop in about 0.9 s, healthy again after about 11 s, books kept.
