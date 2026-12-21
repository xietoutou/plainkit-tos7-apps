# Euterpe 1.6.4 for TOS 7: test report

Package: `plainkit-euterpe` (x86_64 only). Image, used unmodified and pulled from Docker Hub:
`ironsmile/euterpe:v1.6.4` (the project's own image. Since 1.6.0 it is published for amd64 only) (Euterpe: GPL-3.0).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the image is pulled, the containers created and started. Euterpe was
used from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. The music in
the tests and screenshots was made for this test: synthesized melodies with made-up artist, album and track names and
drawn covers.

## Packaging notes

- Two containers from the same image, both `1000:1000`, read-only root file system, all capabilities dropped,
  `no-new-privileges`, `/tmp` on tmpfs:
  - `plainkit-euterpe-init` writes the settings and the login file, then idles.
  - `plainkit-euterpe` on 18216, the only published port.
- Euterpe is built with cgo and looks up its own user in `/etc/passwd` at start. With uid 1000 not in the image's
  passwd file it stops ("user: unknown userid 1000"). Instead of running it as root, the helper copies the image's
  `/etc` to `etc/` at every start and adds one line for uid 1000 to `passwd` and `group` (`shadow` is not copied).
  Euterpe mounts that folder read-only on `/etc`.
- `music/` is the library, mounted read-only. Euterpe watches it, so added or removed files show up while it runs.
- Settings (`secrets/config.json`, 600, rewritten by the helper at every start): sign-in required, the account from
  the login file, `download_artwork` off (upstream would look up covers at MusicBrainz, Cover Art Archive and
  Discogs), `access_log` off, the log to the container output (upstream writes `euterpe.log` into the data
  folder, where it keeps growing). The key that signs sign-in tokens (`secrets/jwt_secret`, 128 hex) is made on
  the first start and made again when the login file changes.
- Sign-in: `login/admin-password.txt` (mode 644, Username `admin`, random password) is written when missing. A
  missing or invalid line stops the helper with a message. Euterpe has one account, used by the web player, its
  API and the Subsonic API.

## Results (x86_64)

| Test | Result |
|---|---|
| Fresh install: both containers healthy 10 seconds after the start, uid 1000, CapEff 0, NoNewPrivs 1 | PASS |
| `login/admin-password.txt` created (644), `secrets/` files 600. Sign-in with it works, a wrong password returns to the sign-in page with "Wrong username or password" | PASS |
| 11 tracks in 3 album folders copied into `music/` while running: all listed within seconds, with tags and the covers from the folders. A file added and removed later shows up and goes away | PASS |
| Web player: load all, filter by artist and album, search, play (the browser played the stream), cover shown | PASS |
| API: token sign-in works, wrong password 401. Subsonic API (`getArtists`) with the password works, a wrong one returns error 40 | PASS |
| Anonymous: `/`, `/browse`, `/v1/browse`, `/album/1`, `/file/1`, `/search/...`, `/add_device/`, `/new_qr_token/` and the Subsonic calls return 401 or the sign-in page. Only `/login/`, the Subsonic ping and static files are open | PASS |
| Restart: healthy after 5 s, sign-in tokens kept | PASS |
| Name and password changed in the file, restart: healthy after 5 s, the new pair works, the old pair and an old token are rejected | PASS |
| Invalid login file (password too short): the helper stops with the message, Euterpe keeps the last settings. With the file fixed the app is healthy again after 6 s | PASS |
| No password in the container logs | PASS |
| `docker kill` then start: healthy after 4 s (the old pid file does not block). Compose down and up: healthy after 4 s, library there. `docker stop` takes about 0.5 s, exit 0 | PASS |
| No connections from the containers during a 60 s watch. The web pages load only from the Euterpe host | PASS |
| Memory: Euterpe about 29 MB, helper under 1 MB. Image: 69 MB | PASS |
