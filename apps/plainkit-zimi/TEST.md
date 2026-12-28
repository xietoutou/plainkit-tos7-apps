# Zimi 1.16.4 for TOS 7: test report

Package: `plainkit-zimi` (x86_64 and aarch64). Image, used unmodified and pulled from Docker Hub:
`epheterson/zimi:1.16.4` (the project's own image, Zimi: GPL-3.0-or-later).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the image is pulled, the container is created and started. Zimi was
used from a browser outside the Docker host's network, through the published port over plain HTTP.

## Packaging notes

- One container (Python server on port 8899, published as 18253). The upstream image starts as root to chown its
  data folder and then drops to uid 1000. Here it runs as `1000:1000` from the start (the App Center makes the
  folders for that user), so nothing runs as root. All capabilities dropped, `no-new-privileges`, read-only root
  file system (writes go to `config/`, `zims/` and a `/tmp` tmpfs), `init: true` as upstream asks for.
- Upstream's compose file uses `network_mode: host` for LAN discovery and BitTorrent seeding. Here the container is
  on its own bridge network with only the web port published.
- A fresh Zimi waits for a setup page that a remote client can only answer with a key from the log. Here the start
  command writes a random admin password on the first start: its hash goes to `config/password` (Zimi's own
  password file, 600), the clear text to `config/admin-password.txt` (600) for the owner to read with File Manager.
  The password is not in the environment, the logs or `docker inspect`, and it can be changed in Settings, Access.
- `ZIMI_UPDATE_CHECK=never` (the App Center updates the app) and `ZIMI_TORRENT=0` (downloads over HTTPS from the
  Kiwix mirrors, nothing uploaded to strangers). The other optional downloads (capture browser, voices, OCR,
  satellite data, Almanac HD) are upstream's default "ask", so they happen only when an admin presses the button.
- Health check: `GET /health` from inside the container, start period 10 minutes as upstream (a first start on a
  big library builds title indexes).

## Results (x86_64)

| Test | Result |
|---|---|
| Fresh install: healthy in about 10 s. Process uid 1000, CapEff 0, no privileged mode, no host network, `init` on. Writing to `/app` and `/usr` fails | PASS |
| First start writes `config/admin-password.txt` and `config/password` (both 600). No setup page: the home page opens at once with the built-in Games and Almanac | PASS |
| Library manager without sign-in: `/manage/status`, `/manage/stats`, `/manage/users`, `/manage/downloads` answer 401. Wrong password 401, the generated password signs in as admin (browser and API) | PASS |
| Catalog: the Kiwix catalog (2,729 entries) is listed by language and searchable. "Ray Charles" (Wikipedia selection, 29.9 MB) downloaded with one click over HTTP from a Kiwix mirror, registered without a restart | PASS |
| `.zim` file copied into `zims/` by hand (Bash documentation from DevDocs): shown after Refresh cache in Settings | PASS |
| Search across all ZIMs ("Georgia on My Mind": 11 results with snippets and pictures), article opened with its table of contents, phone sized window (390 x 844) | PASS |
| Browser: only the app's host, also while reading articles and in the library manager | PASS |
| No admin password in the logs or in `docker inspect` | PASS |
| Containers: no outside connections during a 120 s watch with a restart (nobody in the library manager) | PASS |
| `docker stop`: 0.6 s, exit 0. Killed, then started: answers after 1 s. compose down and up: healthy after 9 s, password and both ZIMs unchanged | PASS |
| Memory: about 320 MB with three ZIMs. Image: about 750 MB | PASS |

## Results (aarch64)

Same package with the arm64 image, run on the x86_64 host under QEMU user emulation.

| Test | Result |
|---|---|
| The container runs arm64 code (`uname -m` aarch64), uid 1000, CapEff 0. Healthy in about 100 s under emulation, password file written | PASS |
| `.zim` file copied into `zims/`: listed after a restart, search finds its articles, an article renders in the browser | PASS |
| Sign-in with the generated password, library manager answers | PASS |

## Notes for users

- Sign in as `admin` with the password from `config/admin-password.txt`, change it in Settings, Access, then delete
  the file.
- Reading needs no sign-in by default: anyone who can reach port 18253 can read the library. Choose private access
  in Settings, Access to require an account.
- Files copied into `zims/` by hand appear after Refresh cache in Settings (or a restart).
- When an admin opens the library manager, Zimi asks the Kiwix catalog for updates. Downloads come from the Kiwix
  mirrors over HTTPS. Wikipedia files are large (the full English one is over 100 GB).
