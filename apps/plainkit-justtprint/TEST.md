# JusttPrint 10.23.2 for TOS 7: test report

Package: `plainkit-justtprint` (x86_64 and aarch64). Image, used unmodified and pulled from Docker Hub:
`ace2123/justtprint:10.23.2` (the project's own image, JusttPrint: MIT).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the image is pulled, the container is created and started. JusttPrint
was used from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. The models
in the tests and screenshots were made by a script for the test (simple shapes: a cube, a clip, a cup, a gear, a
top, rings and a ZIP with two parts), the user names are made up.

## Changes since 10.22.0 (reviews of 2026-12-25 to 12-31, aarch64)

The review said "online installation failed", its report has no error ("the step-4 manual installation result was not
available"). The arm64 image is on Docker Hub (about 425 MB to download) and was pulled, installed and started again
for this version, see the aarch64 results.

| Review item | Change |
|---|---|
| S11 file permissions | `login/login.txt` mode 600, `login/` and `data/` mode 700 (before: 644 and 755) |
| T1 CVE | JusttPrint 10.23.2, upstream's newest release (2026-12-31). What a scanner still lists is in upstream's image: Debian packages without a fixed version and npm modules that upstream pins |

10.23.2 installed over a 10.22.0 folder: sign-in and models kept.

## Packaging notes

- One container, `1000:1000`, all capabilities dropped, `no-new-privileges`, read-only root file system, `/tmp` is
  a tmpfs. Upstream's entry script starts as root to change owners and then drops to the user, it is not used:
  the app is started directly as uid 1000 with upstream's own variables (`JUSTTPRINT_USER_DATA=/data`,
  `STL_HOME=/models`, the Chromium path) and the same Node options.
- Sign-in: upstream makes the admin account from `JUSTTPRINT_USERNAME` / `JUSTTPRINT_PASSWORD` and then sets that
  account's password from them on every start (it cannot be changed in the app, upstream shows the account with a
  `JUSTTPRINT_PASSWORD` badge). Here both come from `login/login.txt` (600, a random password is written when the
  file is missing), read at each start and exported to the app only, so they are not in `docker inspect`. The file
  is checked first: user name as upstream allows (a letter or digit, then up to 63 letters, digits or `. _ @ -`),
  password 12 to 64 characters without spaces or quotes. A wrong line stops the start with a message.
- First start: before the app runs, the app's own database code (`src/core/db-init.js`) makes the database, then
  two settings that contact other hosts by themselves are set off: the update check (every browser asks
  `api.github.com` after signing in) and the translation of model names and notes (upstream's default is the free
  service `api.mymemory.translated.net`). A marker in `data/.plainkit` makes later starts skip this, so both can be
  turned on again in the settings.
- Thumbnails: drawn by the headless Chromium in the image (upstream's SwiftShader flags). Puppeteer no longer adds
  `--disable-component-update`, and on its own this Chromium asked Google servers for component updates
  (`update.googleapis.com`, `edgedl.me.gvt1.com`), the time (`clients2.google.com`) and accounts
  (`accounts.google.com`), seen in its net log. `JUSTTPRINT_CHROMIUM_ARGS` keeps upstream's flags and adds
  `--disable-component-update` and a proxy address where nothing listens for every host except `127.0.0.1` (the
  only one the thumbnail page needs), so these requests go nowhere.
- Sign-in page: without a session upstream sends only browsers (`Accept: text/html`) to `/login` and answers other
  requests for `/` with 401. A small file loaded before the app changes that one check so every GET of `/` without a
  session is sent to `/login` (JSON requests and the API still get 401). The start stops with a message if a later
  image has changed that line.
- Upload: the browser's Upload saves into `models/Uploads`, which the app expects to exist. It is made at each start.

## Results (x86_64)

| Test | Result |
|---|---|
| Fresh install: `login/login.txt` written, update check and translation set off, healthy after 7 s. The app process (node) uid 1000, CapEff 0, NoNewPrivs 1. Writing to `/app` and `/etc` fails (read-only) | PASS |
| `/` without a session: 302 to `/login`, `curl -L` ends at 200. API without a session 401, JSON request for `/` 401 | PASS |
| Wrong password 401, the file's password 200 (also in the browser), admin role | PASS |
| 7 model files put into `models/`: scanned at start, 7 thumbnails drawn by the server's Chromium in 2 s, cards, model details, the model's own page with the 3D view, categories from the folders | PASS |
| Upload in the browser (Add New Model, Upload): the file is saved in `models/Uploads/Phone Stand/`, scanned and given a thumbnail. Before `models/Uploads` was made at start this failed with "The folder does not exist" | PASS |
| Viewer added in Settings, Users & Access: signs in with role viewer, cannot delete files | PASS |
| Password changed in the file and a restart: new password 200, old password 401, the earlier session signed out. Password too short, with a space, or a user name starting with `-`: message in the log, the app does not start until the file is fixed. File saved with Windows line ends: works | PASS |
| New user name in the file: a second admin account with that name is made, the old one keeps its password (documented, delete it in Settings, Users & Access) | PASS |
| Browser on home, models, filament, printing, settings and a model page: only the app's host and its WebSocket. Container: no connections to other hosts during a 150 s watch while browsing and a 110 s watch after a start (before the Chromium flags: Google servers within the first minute) | PASS |
| No passwords in the logs or in `docker inspect` | PASS |
| `docker restart`: page after 5.0 s, healthy. `docker stop` 0.5 s (exit 0). `docker kill` then start: 5.1 s. Compose down and up: 5.2 s, models, users and sign-in kept | PASS |
| Memory: about 380 MB with 8 models (Node and the thumbnail Chromium). Image: about 405 MB download, 1.16 GB unpacked | PASS |

## Results (aarch64)

The arm64 image of the same tag, run under QEMU (`uname -m` aarch64, the node program's ELF machine type 0xb7,
aarch64): healthy 33 s after the container start, `/` 302 to `/login` and 200, the file's password signs in, wrong password 401, the 7
models scanned into the database, update check off, `docker stop` 0.6 s (exit 0).
The server's thumbnail Chromium does not start under QEMU (its GPU process cannot be launched there: "ptrace:
Function not implemented", also with upstream's flags alone), so the app falls back to drawing thumbnails in the
open browser as upstream does ("Thumbnails still render in open browsers"): the models page showed the thumbnails
of all models. This is a limit of the emulation, on an ARM NAS the server draws them as on x86_64.

## Notes for users

- Change the admin password in `login/login.txt` and restart the app. Other users change theirs in the app.
- Keep the listen port in Settings, JusttPrint Backend at 5000: the package publishes container port 5000 as
  18238. HTTPS can be set up there, it is not published by this package.
- AI tagging (OpenAI, Claude, Gemini, Puter, Ollama), adding models from Printables, Thingiverse or MakerWorld
  links, Bambu Lab printers on the LAN, Home Assistant, Discord, webhook or e-mail alerts, Google translation,
  Spoolman and the SpoolmanDB list contact those services only after a user sets them up or asks for them.
- Share links and QR codes, when made, open a model or a collection for whoever has the link.
