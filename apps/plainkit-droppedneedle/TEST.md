# DroppedNeedle 3.4.0 for TOS 7: test report

Package: `plainkit-droppedneedle` (x86_64 and aarch64: `droppedneedle/droppedneedle:v3.4.0`, the official image of
the DroppedNeedle project on Docker Hub for amd64 and arm64, plus `busybox:1.37.0-musl` for the first-account step).
The images are used unmodified (DroppedNeedle: AGPL-3.0).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the images are pulled, created and started. DroppedNeedle was used
from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. The test library was
three small albums of generated tones (FLAC with made-up artist and album tags), no real recordings.

## Packaging notes

- App service: `user: 1000:1000`, all capabilities dropped, `no-new-privileges`, read-only root file system, `/tmp`
  as a 64 MB tmpfs, port 8688 published as 18165. The image's entrypoint skips its root user setup when it is
  started as a non-root user, so the package starts it directly as uid 1000.
- Data: `config` (database, settings, the key for stored service passwords), `cache`, `plugins`, `imports` and
  `media` (mounted as `/data`). The start step creates `media/music` for the library and `media/downloads` for
  download clients. Both are on the one `/data` mount, so imports are moved, not copied (upstream advice).
  `SLSKD_DOWNLOADS_PATH` is set to `/data/downloads/slskd`, temporary files go to `cache/tmp`, `UMASK=027`.
- Time zone: the first line of `config/timezone` (created as `UTC`) is checked against `/usr/share/zoneinfo`
  (no `..`), otherwise UTC is used with a message in the log, and it is exported as `TZ` for the daily scans.
- First account: a fresh DroppedNeedle makes whoever opens it first the admin. A small busybox service starts after
  the app is healthy, writes `login/admin-password.txt` (user `admin`, random password, mode 644, never
  overwritten) and creates that admin through `POST /api/v3/auth/setup`. If `GET /api/v3/auth/setup/status` says
  an account exists, it does nothing. It then idles, its health check reports when it is done.
- Health check: the image's own `droppedneedle --health-check`.

## Results

| Test | Result |
|---|---|
| Fresh install: both services healthy after about 10 s, app process uid 1000, CapEff 0, NoNewPrivs 1, read-only root, only bind mounts | PASS |
| Login file created (user admin, random password, mode 644), admin account created by the setup step, `config/data_enc.key` mode 600, `media/music` and `media/downloads` created | PASS |
| Anonymous: `/api/v3/me`, `/api/v3/library/stats`, `/api/v3/library/albums`, `/api/v3/admin/users`, `/api/v3/settings/library` 401. Setup status says no setup is needed, a second `POST /api/v3/auth/setup` 409 | PASS |
| Login with the file's password 200 (role admin), wrong password 401. Session cookie HttpOnly, SameSite=Lax, not Secure, so sign-in works over plain HTTP. Browser login from the LAN IP works, a wrong password shows "Invalid username or password" | PASS |
| Admin creates a user (201). The user signs in with role user and gets 403 on `/api/v3/admin/users` and `/api/v3/settings/library` | PASS |
| Library: root `/data/music` added under Settings > Library, Scan for changes: 12 tracks, 3 albums, 3 artists indexed, shown on the Library and Albums pages | PASS |
| Playback in the browser: `/api/v3/stream/local/<id>` 206 `audio/flac`, the player plays and advances | PASS |
| Restart of both services: the setup step logs that an account exists and changes nothing, login still works | PASS |
| `config/timezone` = Asia/Bangkok: the schedule API reports server time zone Asia/Bangkok. Unknown name (`Mars/Base`): message in the log, UTC used | PASS |
| `docker kill` then start: healthy, library and accounts intact | PASS |
| Uninstall and reinstall with data kept: login, library and the closed first-admin setup kept | PASS |
| Memory: about 75 MB (app), under 1 MB (setup step) | PASS |

Not tested: download clients and indexers (DroppedNeedle includes none, they are the user's own) and drop imports.

## Outside services

DroppedNeedle sends no usage data. Its Settings > Diagnostics page lists the outside services it uses, and they
are all named in the package's privacy note. With default settings: BrainzMash (`api.brainzmash.cc`, the default
MusicBrainz mirror), Cover Art Archive, Deezer, Wikimedia, ListenBrainz, GitHub (update check, changelog) and Have
I Been Pwned (only the first 5 characters of a password's SHA-1 hash, when a password is set or changed). Every
other service (AcoustID, LRCLIB, Last.fm, Spotify, YouTube, Plex, Jellyfin, Navidrome, Discogs, iTunes,
TheAudioDB, Open-Meteo, Skiddle, Ticketmaster, Newznab or Prowlarr, slskd, SABnzbd, NZBGet, Deemix) is used only
after it is set up. The Home and Discover pages show popular albums from these services.

## Notes for users

- Copy music into `media/music`, then add the root `/data/music` under Settings > Library and scan.
- DroppedNeedle drives a download client you run yourself (slskd, SABnzbd, NZBGet or Deemix). Let it save
  completed downloads in a folder under `media/downloads` and set it up under Settings > Download Client. Clients on
  the NAS are reached at the LAN address of the NAS, not `localhost`.
- The password can be changed under Profile > Account. The login file keeps the first password and is not updated.
