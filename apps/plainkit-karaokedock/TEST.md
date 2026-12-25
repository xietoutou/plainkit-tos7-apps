# KaraokeDock 4.2.2 for TOS 7: test report

Package: `plainkit-karaokedock` (x86_64 and aarch64). Images, used unmodified and pulled from Docker Hub:
`haggardj2/karaokedock:4.2.2` (the project's own image, KaraokeDock: MIT) and `postgres:18.7-alpine3.25`.

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the images are pulled, the containers are created and started.
KaraokeDock was used from a browser outside the Docker host's network, through the published port over plain HTTP.
Test library (made up for the test, no real songs): four generated MP4 karaoke tracks named
`PK001 - The Lanterns - Harbour Lights.mp4` and so on, a generated M4A as break music, and the singers
"Rosa T", "Ben K", "Ana P" and "Mia L".

## Packaging notes

- Two containers, both `1000:1000`, all capabilities dropped, `no-new-privileges`, read-only root file systems,
  `/tmp` a tmpfs. Upstream's image runs as root through npm, here the app container runs upstream's own steps
  (`scripts/migrate.sh`, then `tsx src/index.ts`) as uid 1000. The database is PostgreSQL 18 as upstream's
  compose file uses, its password is random (`secrets/db_password`, 600, made on the first start) and is passed
  as a file, not in the environment.
- Sign-in: upstream makes the first admin with a random password printed in the log. Here the admin comes from
  `config/login.txt` (600, Username `admin` and a random password are written when the file is missing): before
  the app starts, a file that differs from the last one applied (a SHA-256 in `config/.plainkit/applied`) is
  written to the database the way upstream's `reset-credentials` script does it (bcrypt hash in `users` and in the
  `admin.password` setting, sessions cleared). The values go in on stdin, not on a command line or in the
  environment. The file is checked first (username letters, digits and `. _ - @`, password 8 to 64 characters, no
  spaces, Windows line ends are fine), a wrong file stops the start with a message. `ADMIN_PASSWORD` is not used,
  because upstream's legacy `/api/admin/login` would keep accepting it.
- Folders: `karaoke/` (tracks), `breakmusic/` (read only for the app), `playlists/` (saved break playlists are
  exported there as M3U, upstream's default `/media/playlists`), `downloads/` (yt-dlp copies), `images/`,
  `snapshots/`, `config/`, `secrets/`, `db/`.
- `ORIGIN` and `WEB_APP_URL` are not set: the Player's QR code uses the address the Player was opened with (it can
  be fixed in Admin, System). Sign-in uses a header token, not cookies, so plain HTTP on the LAN works.
- Stopping: the shell stays process 1 and stops the app (SIGTERM), exit 0. PostgreSQL shuts down cleanly.

## Results (x86_64)

| Test | Result |
|---|---|
| Fresh install: database healthy, app healthy after about 8 s, "database migrations done" and "admin sign-in set from config/login.txt" in the log, no upstream bootstrap password. Both processes uid 1000, CapEff 0. Writing to `/app`, `/etc` and `/media/breakmusic` fails (read-only). `login.txt` and `db_password` 600 | PASS |
| Without a session: `/`, `/request`, `/host`, `/admin`, `/player`, `/health` load (the host and admin pages ask for the sign-in), `/api/admin/settings` 403. Wrong password "Invalid credentials", the file's login works (role admin), the legacy `/api/admin/login` takes the same password | PASS |
| Admin, Media Libraries: `/media/karaoke` added and scanned, 4 tracks with artist, title and disc ID, durations filled in. Break Music: `/media/breakmusic` added and scanned (1 track). A saved break playlist was exported to `playlists/Interval Mix.m3u` | PASS |
| `/request` as three guests: name entered, local search, songs added to the queue. `/host`: three singers in the rotation with their next song, Play started PK001. `/player`: "Up Next" with the singer, then the video playing (current time advancing), singer ticker, QR code for `http://<address>:18244/request` made by the app itself (`/api/qr`) | PASS |
| `login.txt` changed to a new username and a password with `$`, `'` and `"`, restart: "sign-in set" in the log, the old session and the old login refused (also on the legacy endpoint), the new one works, the admin row renamed. Next start with the same file: not set again. 5-character password, username with a space, missing username, password with a space: message in the log, the app does not start. Old file back: admin works again | PASS |
| No password, token or database URL value in the logs or in `docker inspect` (only the entry script text) | PASS |
| Browser: the app's host, `fonts.googleapis.com` and `fonts.gstatic.com` (Inter and Material Symbols, the icons need them), `www.youtube.com/iframe_api` on the Player, the app's WebSocket. Containers: no outside connections during a 130 s watch from a restart (Karaoke Nerds is contacted when a guest searches with online search on, as the description says) | PASS |
| `docker restart` 0.7 s (app) and 0.6 s (database). `docker stop` 0.5 s each, exit 0. SIGINT exit 0. Database restarted under the running app: searches work again at once. Both killed, then started: database recovers, both healthy. Compose down and up: tracks, queue and playlists kept | PASS |
| Memory: app about 180 MB, database about 35 to 45 MB. Images: about 700 MB and 316 MB unpacked | PASS |

## Results (aarch64)

The arm64 images of the same tags, run under QEMU (`uname -m` aarch64): migrations done, "sign-in set from
config/login.txt", both containers healthy within 40 s, `/request` and `/health` answer, the file's login works and
a wrong one is refused, ffmpeg and yt-dlp present, `docker stop` 0.9 s each (exit 0). The health check's start
period is 120 s for slower ARM NAS models.
