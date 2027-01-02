# Chaptarr 0.9.1000 for TOS 7: test report (package 0.9.1000.1)

Package: `plainkit-chaptarr` (x86_64 and aarch64). Image, used unmodified and pulled from Docker Hub:
`chaptarr/chaptarr:0.9.1000` (the project's own image, the current stable release, Chaptarr: GPL-3.0).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the image is pulled, the container is created and started.
Chaptarr was used from a browser outside the Docker host's network, through the published port over plain HTTP.
The library in the tests and screenshots: four authors whose works are in the public domain (Jane Austen, Charles
Dickens, Mark Twain, Leo Tolstoy) added from upstream's metadata service, and an 8-second generated MP3 as a sample
audiobook. No indexer or download client was added.

## Changes since package 0.9.1000 (reviews of 2026-12-25 to 12-31, aarch64)

The review said "online installation failed" while its report says "installed and started successfully". The arm64
image is on Docker Hub (about 340 MB to download) and was pulled, installed and started again for this version, see
the aarch64 results. The first start needs up to 2 minutes on a slow CPU before the page answers.

| Review item | Change |
|---|---|
| C6 data collection | The store text now says it too, not only the README: book data and update checks come from `api2.chaptarr.com`, with what is sent (search text, book IDs, names of files being matched, app version), and that no usage statistics are sent |
| S11 file permissions | `config/login.txt` and `config/config.xml` mode 600, `config/` mode 700 (before: 644 and 755). The library in `data/` keeps the usual permissions for other apps |

Installed over a 0.9.1000 folder: the same sign-in works.

## Packaging notes

- One container, `1000:1000`, all capabilities dropped, `no-new-privileges`, read-only root file system, `/tmp` a
  tmpfs. Upstream's entry script starts as root to change owners with `gosu`, it is not used: the package starts
  upstream's own command (`dotnet /app/Chaptarr.dll -nobrowser -data=/config`) as uid 1000.
- Sign-in: a new upstream install starts with authentication method "None". Until the first visitor sets a login,
  `/initialize.json` gives anybody the API key (checked: it does). Here `config.xml` is written before the first
  start (600) with a random API key and forms sign-in, so the first page is the login page. The user comes from
  `config/login.txt` (Username `admin` and a random password are written when the file is missing): after each
  start where the file differs from the last one applied (a SHA-256 in `config/.plainkit/applied`), it is set with
  the app's own API (`PUT /api/v1/config/host` with the API key, done by the image's PHP). The values are passed on
  stdin, not on a command line or in the environment. The file is checked first (username 1 to 64 characters,
  password 8 to 64, no spaces, Windows line ends are fine), a wrong file stops the start with a message.
- `data/` is mounted at `/data` for the library and downloads, `audiobooks/` and `ebooks/` are made there for the
  root folders.
- Stopping: the shell stays process 1 and stops the app (SIGTERM, which .NET handles), exit 0. The in-app updater
  cannot write to the read-only app files, the description says that new versions come with the package.

## Results (x86_64)

| Test | Result |
|---|---|
| Fresh install: healthy after 15 s, "sign-in set from config/login.txt" in the log. Process uid 1000, CapEff 0, NoNewPrivs 1. Writing to `/app` and `/etc` fails (read-only). `config.xml` 600 with forms sign-in | PASS |
| Without a session: `/` and `/initialize.json` 302 to `/login`, `/api/v1/system/status` 401. Wrong password back to the login page (`loginFailed`), the file's username and password open the library | PASS |
| Root folder `/data/audiobooks` added in Settings (accessible, free space shown). Author search (Goodreads provider) and adding four authors: their books, editions and series listed, covers shown. Sample MP3 in the author's folder: Rescan Folders matched it to "Pride and Prejudice" (book file listed) | PASS |
| `login.txt` changed to a new username and a password with `$`, `'` and `"` (Windows line ends), restart: "sign-in set" in the log, old login refused, new one works. Next start with the same file: not set again. 5-character password, username with a space, missing username: message in the log, the app does not start | PASS |
| No password and no API key in the logs, the log files or `docker inspect` | PASS |
| Browser on library, author, books, add and status pages: only the app's host (covers come through the app). Container: during a 130 s watch with a restart, connections only to `api2.chaptarr.com` (upstream's metadata and update service, as its README says) | PASS |
| `docker restart` 0.8 s. `docker stop` 0.5 s (exit 0, "Exiting main" in the log). `docker kill` then start: healthy. Compose down and up: authors, files and the changed login kept | PASS |
| Memory: about 120 to 160 MB. Image: about 920 MB unpacked. Cover cache (`config/MediaCover`): about 1.2 GB for the four authors (more than 20,000 editions), said in the description | PASS |

## Results (aarch64)

The arm64 image of the same tag, run under QEMU (`uname -m` aarch64): `config.xml` made with forms sign-in, healthy
after 55 to 77 s, "sign-in set from config/login.txt" in the log, `/initialize.json` 302 to the login page, the file's
login opens the library, `docker stop` 1.1 to 1.5 s (exit 0). The health check's start period is 120 s for slower
ARM NAS models.
