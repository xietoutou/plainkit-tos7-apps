# Black Candy 3.2.2 for TOS 7: test report

Package: `plainkit-blackcandy` (x86_64 and aarch64: `blackcandy/blackcandy:3.2.2`, the official image of the Black
Candy project on Docker Hub for amd64, arm64 and arm/v7). The image is used unmodified (Black Candy: MIT).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directories are owned by 1000:1000, then the image is pulled, created and started. The site was opened
from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- One container, `user: 1000:1000` (the image's own user `app` has the same uid), read-only root filesystem, all
  capabilities dropped, `no-new-privileges`. `/tmp`, `/rails/tmp` and `/rails/log` are tmpfs (the app logs to
  stdout). `HOME=/tmp` because the image's home folder is not writable for uid 1000.
- Folders on the NAS: `storage` (the SQLite databases for the library, users, cache, cable and job queue, the
  album covers, and the generated `SECRET_KEY_BASE`), `music` (mounted read-only at `/media`, `MEDIA_PATH=/media`)
  and `login`.
- Thruster, the image's web front, listens on 8080 instead of 80 (`HTTP_PORT`), published as 18153. Puma behind it
  is bound to `127.0.0.1:3000` only (tested: listening sockets are `:::8080` and `127.0.0.1:3000`). The job queue
  (Solid Queue) runs inside Puma.
- The image's entrypoint generates a new `SECRET_KEY_BASE` on every start, which signs everybody out after each
  restart. The package's start script creates it once in `storage/.secret_key_base` (mode 600) and reuses it.
- First start: `rails db:prepare` creates the databases and runs the upstream seed, which creates the
  administrator `admin@admin.com` with the public password `foobar`. A small `rails runner` script then gives that
  account the e-mail `admin@example.com` and a random password from `login/admin-password.txt` (mode 644, readable
  with File Manager). Tested: `admin@admin.com` / `foobar` is refused ("Wrong email or password").
- Reset: an empty file `login/reset-admin-password` sets the password of the e-mail in the login file back to the
  file's password on the next start (and creates that administrator if no account has that e-mail), deletes all
  sessions of that account (web sign-ins and API tokens of the mobile apps are signed session ids), and is then
  removed. If the reset fails the app still starts and logs the reason.
- Health check: `wget http://127.0.0.1:8080/up`.

## Results

| Test | Result |
|---|---|
| Fresh install, both arches' compose valid (`build.py`, `check.sh`) | PASS |
| Healthy after first start | PASS, 15 s |
| Runs as uid 1000, only 8080 reachable from outside the container | PASS |
| Sign-in from the LAN IP with the e-mail and password from the login file | PASS |
| Default account `admin@admin.com` / `foobar` | refused (PASS) |
| Library sync (Settings, Library, Sync) of 12 test files in 4 folders (MP3 and FLAC with tags and embedded covers) | PASS: 4 albums, 4 artists, 12 songs, covers shown |
| Playback in the browser: FLAC and MP3 (`/stream/new`, 206 `audio/flac` and `audio/mpeg`), progress advancing | PASS |
| Mobile app API: `POST /api/v1/authentication`, song details and stream with the returned token | PASS (200, `audio/mpeg`) |
| Add a family account under Manage Users, sign in with it | PASS |
| Family account (not administrator) opens Manage Users | 403 (PASS) |
| Change the administrator password under Update Profile, then reset with the marker file: changed password refused, file password works, a saved session of that account is signed out | PASS |
| Reset with an e-mail in the login file that has no account (`Boss@Example.com`): new administrator `boss@example.com` created, can open Manage Users | PASS |
| Uninstall keeping data and reinstall: library, users and covers kept, a saved session is still signed in (persistent `SECRET_KEY_BASE`), no reset lines in the log | PASS |
| Anonymous volumes after install and reinstall | none (PASS) |
| Page responses with status 400 or higher while browsing | none |
| Memory | about 220 MB with the job queue running |

## Network

The server itself only contacts Discogs (`api.discogs.com`) when a Discogs token is entered in Settings, to fetch
missing album and artist images. The browser loads user pictures from Gravatar (`www.gravatar.com/avatar/<md5 of
the e-mail>`). Both are stated in the app description.
