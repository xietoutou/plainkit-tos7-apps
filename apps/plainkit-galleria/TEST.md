# Galleria 1.3.0 for TOS 7: test report

Package: `plainkit-galleria` (x86_64 only: upstream publishes an amd64 image only). Image, used unmodified and
pulled from Docker Hub: `tedcharles/galleria:v1.3.0` (the project's own image, Galleria: GPL-3.0).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the image is pulled, the container is created and started.
Galleria was used from a browser outside the Docker host's network, through the published port over plain HTTP.
Test media: eight landscape pictures drawn by a script for this test (2400x1600 JPEG with camera EXIF), an 8 s
1280x720 video made from one of them, and a 300 MB 1080p video for the upload test.

## Packaging notes

- Upstream starts with a setup page that lets whoever opens a new install first create the administrator, and its
  README asks to keep setup private until then. Here the first start listens on 127.0.0.1 only, creates the
  administrator from `config/login.txt` through upstream's own setup API, and only then opens the port. The file
  is made on the first start (600, Username `admin` and a random password). It is checked first (username as
  upstream requires, password 8 to 72 characters without spaces, quotes or backslashes, Windows line ends and
  trailing spaces are fine). A wrong file or a failed setup stops the start with a message and the port stays
  closed. After that the account lives in Galleria (password changes, MFA, passkeys) and `login.txt` is not read
  again.
- Setup saves the address it was called on as the site address and Galleria then refuses other host names, with no
  setting to change it. The package clears it right after setup, so Galleria follows the address in the browser
  (IP or any host name). `config/address.txt` (template made, 600) can set the address for invitation links and
  e-mails: it is checked and passed as `DOMAIN`. Then only that host name and IP addresses are accepted.
- `PORT` and `BACKEND_PORT` are both 3000, so the app has one port whatever the saved settings say.
  `GALLERIA_INSTALL_ANALYTICS=false` (no install report to galleria.website). `TRUSTED_PROXIES=loopback`, so
  clients on the LAN cannot set their own address with forwarded headers (rate limits and sign-in records).
- The container runs as `1000:1000`, with all capabilities dropped, `no-new-privileges`, a read-only root file
  system and `/tmp` a tmpfs. Uploads are streamed to a temporary file in `data/photos`. Galleria handles SIGTERM
  itself and is process 1 after setup.

## Results (x86_64)

| Test | Result |
|---|---|
| Fresh install: healthy after about 10 s, "administrator admin created", then "listening on 0.0.0.0:3000". `/api/setup/status` says setup complete, the setup API answers 409. Process uid 1000, CapEff 0. Writing to `/app`, `/etc` and `/usr` fails. `login.txt`, `address.txt`, `config.json` and `gallery.db` 600 | PASS |
| Sign-in on `/admin` with the file's login: admin role. Wrong password 401. Host headers `192.168.1.50:18246`, `tnas.local:18246` and `photos.example.com` all served | PASS |
| Album with six photos (the + button, then upload): thumbnails and optimized copies made, EXIF camera shown in the viewer. Second album with two photos and the video: poster image and HLS renditions 240p, 360p and 720p made. Visibility: published, on homepage, downloads. Public homepage and album pages without sign-in, full-screen viewer, the video plays (1280x720, HLS) | PASS |
| 300 MB 1080p video uploaded through the API in under 1 s, 1080p rendition added, no temporary file left. Memory up to about 840 MB while FFmpeg converted it, about 310 MB afterwards | PASS |
| Invitation (viewer): without `address.txt` the link is upstream's fallback `http://localhost:3000/invite/...`. With `Address: http://<test host address>:18246/` (trailing slash) and a restart: "site address ... from config/address.txt", the link uses it, IP addresses still served, `tnas.local` refused (400). The invited user set a password, signed in as viewer, admin pages 403. Bad address: message and not used. Empty again: all host names served | PASS |
| Password changed in Galleria, restarted: old password 401, new 200. `login.txt` edited afterwards: ignored (401), the account keeps its password | PASS |
| Fresh installs with a bad `login.txt` (2-character username, password with a space, 5 characters, with `"`, with `\`): message in the log, port closed, no `config.json`. Username `Pete.R_2` with password `Fine-pass$%&9`, and a file with Windows line ends and trailing spaces: administrator created, sign-in 200 | PASS |
| No password in the logs or in `docker inspect` | PASS |
| Browser: only the app's host on the public pages and in the video player. The Users page loads avatars from `www.gravatar.com`. Container: once installed it downloads the IP location database from `download.db-ip.com` (120 MB, once), then no outside connections during a 130 s watch from a restart | PASS |
| `docker restart` about 1 s. `docker stop` 0.45 s, exit 0. SIGINT exit 0. Killed, then started: healthy. Compose down and up: albums, photos and accounts kept | PASS |
| Memory: about 120 MB idle, up to about 840 MB while a 1080p video is converted. Image: about 575 MB | PASS |
