# Koito 0.3.2 for TOS 7: test report

Package: `plainkit-koito` (x86_64 and aarch64: `gabehf/koito:v0.3.2`, the official Koito image published by the
project on Docker Hub for amd64 and arm64). The image is used unmodified (Koito: MIT). One container, no database
service: since v0.2.1 Koito keeps everything in an SQLite database.

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the image is pulled, created and started. Koito was used from anothe
machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. Test listens used invented
artist, album and track names, sent through the ListenBrainz API.

## Packaging notes

- The container runs as `1000:1000` with a read-only root file system (`/tmp` is a tmpfs), drops all capabilities
  and sets `no-new-privileges`. The web client and the ListenBrainz API are served on one port (4110, published as
  18168), so no fixed address is needed and it works with any NAS IP.
- First password: Koito creates one admin account on the first start, with the password `changeme` unless
  `KOITO_DEFAULT_PASSWORD` is set. Before Koito starts, the entrypoint generates a random password once, writes it
  to `login/admin-password.txt` (mode 644) and passes it as `KOITO_DEFAULT_PASSWORD`. Koito uses it only while
  there is no account, so a password changed later in the web interface is never touched. Then `exec /app/app`,
  the image's own entrypoint.
- `umask 077` before Koito starts: the SQLite database (users, bcrypt password hashes, sessions, API keys,
  listens) and the image cache are mode 600/700. The import folder `data/import` is created as 777 first, so NAS
  users can drop history exports there with File Manager.
- The statistics pages are public as upstream intends (like a profile page). Everything that changes data (edit,
  merge, delete, image replacement, listen submission), API keys, export, purge and the account need a session
  or API key. `KOITO_LOGIN_GATE=true` would hide the statistics, but the v0.3.2 web client then shows empty
  placeholders on every page instead of a sign-in form, so the package keeps the upstream default and says so in
  the description and the privacy note.
- Health check: `GET /apis/web/v1/health` over bash `/dev/tcp` (the image has no curl or wget). Start period 60 s.

## Results (x86_64)

| Test | Result |
|---|---|
| Fresh install: healthy after 10 s, process uid 1000, CapEff 0, NoNewPrivs 1, read-only root file system, only bind mounts | PASS |
| `login/admin-password.txt` created (user admin, random 29-character password, mode 644). `changeme` is rejected (401), the file's password logs in (204) | PASS |
| Database files 600, import folder 777, image cache 700 | PASS |
| Anonymous: `user/apikeys`, `export`, `DELETE artist/1`, `DELETE data` all 401. Statistics, top lists and the config endpoint readable (upstream default) | PASS |
| ListenBrainz API: `validate-token` with the default API key valid. 180 imported listens and one single listen submitted (`submit-listens` 200), statistics show 181 plays, 12 tracks, 6 albums, 6 artists | PASS |
| Browser from the LAN IP: home with all-time stats, activity calendar, top artists and albums for each period, artist and album pages, settings > Account sign-in, API Keys, Export | PASS |
| Image replacement through the artist and album pages (multipart upload), served from the image cache | PASS |
| Last.fm history import: a `recenttracks-*.json` file copied into `data/import` by another user (uid 1001) was imported after a restart (3 listens) and moved to `import_complete` | PASS |
| Password changed in the web interface, restart: new password works, old one 401, `admin-password.txt` unchanged | PASS |
| `docker kill` then start: healthy, data and login kept | PASS |
| Uninstall and reinstall with data kept: healthy after 8 s, changed password and all listens kept | PASS |
| Memory: about 80 MB with the test data | PASS |

## aarch64

The arm64 image (`docker image inspect` reports arm64) was installed the same way under QEMU user-mode emulation
(binfmt) with the same compose file: healthy after 10 s, process uid 1000, the password file was written, admin
login with it works, anonymous `user/apikeys` is 401, the API key validates and
181 listens were submitted and counted.

## Outside services

Koito has no telemetry. With the default settings it contacts MusicBrainz (musicbrainz.org, rate limited to one
request per second) to look up artists, albums, aliases and track lengths, and Deezer (api.deezer.com) and the
Cover Art Archive (coverartarchive.org) for artist pictures and album covers. They can be turned off with
`KOITO_DISABLE_MUSICBRAINZ`, `KOITO_DISABLE_DEEZER` and `KOITO_DISABLE_COVER_ART_ARCHIVE`. Last.fm, Subsonic and the
ListenBrainz relay are used only after they are configured. The screenshots were taken with the three lookups
turned off and with cover images drawn for this test, so no real artist pictures appear.

## Notes for users

- Sign in with the settings icon at the bottom left > Account, user admin, password from
  `login/admin-password.txt`. Change it in the same place (Update password). The file keeps the first password.
- Koito logs the first password once, on the very first start (upstream behaviour). The log is visible only to
  NAS administrators.
- Point players and servers that support a custom ListenBrainz server to `http://NAS-IP:18168/apis/listenbrainz/1`
  with the key from Settings > API Keys as the token.
- History exports go into `DockerAppData/plainkit-koito/data/import` (file names must contain
  `recenttracks`, `listenbrainz`, `maloja`, `Streaming_History_Audio` or `koito`). Restart the app to import.
