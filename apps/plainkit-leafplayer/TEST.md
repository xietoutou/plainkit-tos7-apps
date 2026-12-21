# Leafplayer 1.4.0 for TOS 7: test report

Package: `plainkit-leafplayer` (x86_64 only). Image, used unmodified and pulled from Docker Hub:
`paulschwoerer/leafplayer:1.4.0` (the project's own image, published for amd64 only, MIT).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the image is pulled, the containers are created and started. Leafplayer
was used from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. The music in
the tests and screenshots (three albums by made-up artists, synthesized tunes and drawn covers) was made for this test.

## Packaging notes

- Two containers from the same image, both `1000:1000` (the image's own user `node`), read-only root file system, all
  capabilities dropped, `no-new-privileges`, `/tmp` on tmpfs:
  - `plainkit-leafplayer-init` creates `secrets/app_secret` (Leafplayer needs `APP_SECRET`), writes the login file,
    runs upstream's `db:migrate`, adds `/music` as the music folder, sets the account, then scans the music at its
    start and every 15 minutes (upstream's `library:scan`, then `library:clean`).
  - `plainkit-leafplayer` runs `node main.js serve` on 18221, the only published port.
- `NODE_ENV=lan` instead of `production`: in production upstream marks its sign-in cookie `Secure`, which browsers drop
  on plain HTTP, so signing in from the LAN would fail. The other effects of `lan`: data in `./.local` (where `data/`
  is mounted) and error messages of failed requests not replaced by a generic text.
- Accounts: upstream creates them only on the command line or with invitation codes made on the command line. The
  helper creates or updates the account in `login/admin-password.txt` (644, Username `admin`, random password) with
  upstream's own password hashing when the file changes, and ends that account's sessions on a password change.
- Upstream's command line ends with exit code 1 even when it worked, so the helper checks the printed output instead.
- `library:clean` removes songs whose files are gone. It is skipped while `music/` holds no files at all, so a missing
  drive does not empty the library.
- `music/` is mounted read-only in both containers.

## Results (x86_64)

| Test | Result |
|---|---|
| Fresh install: both containers healthy after about 10 s, uid 1000, CapEff 0, NoNewPrivs 1. `data/` contents and `secrets/app_secret` are owner-only | PASS |
| Sign-in with the login file works, a wrong password and an unknown name are refused (401 "Invalid credentials") | PASS |
| Anonymous: account, sessions, albums, artists and the audio stream answer 401. Covers need a valid token (400 without, 401 with a wrong one) | PASS |
| Registration: without an invitation code 400, with a made-up or empty code 401. No invitation codes exist | PASS |
| Music in `music/` is scanned at start: 3 albums, 11 songs with covers, shown in Explore, Artists, Albums and search. Playback of an album and of single songs in the browser (the stream answers 206 range requests), queue shown | PASS |
| A new album copied in: in the library after the helper's next scan. Its folder deleted: removed by the next clean, the others stay | PASS |
| `music/` emptied (as with a missing drive): the clean is skipped, the library stays. Files back: nothing lost | PASS |
| Forced full rescan while browsing: 60 requests during the scan, all 200 | PASS |
| Restart: healthy again within 1 s, sign-in kept (`APP_SECRET` is kept in `secrets/`) | PASS |
| Password changed in the file, restart: the new password works, the old one is refused and the session from before is signed out | PASS |
| A different name in the file: that account is created, the first one stays and keeps its sessions | PASS |
| Restart without a change to the file: sessions kept, nothing applied again | PASS |
| Invalid login file (password too short): the helper stops with the message, the running app keeps the last account. With the file fixed it is healthy again | PASS |
| Login file deleted: a new one with a new random password is written and applied, the old password is refused | PASS |
| No password or `APP_SECRET` in the container logs | PASS |
| `docker kill` then start: answering after 0.5 s. Compose down and up: healthy again, library and accounts there. `docker stop` 0.45 s (app, exit 1 from upstream's shutdown handler), 0.4 s (helper, exit 0) | PASS |
| No connections from the containers during a 60 s watch | PASS |
| Browser: every request goes to the Leafplayer host only | PASS |
| Memory: Leafplayer about 35 MB, helper under 1 MB between scans. Image 204 MB | PASS |
