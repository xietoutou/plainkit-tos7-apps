# Wally 2.5.6 for TOS 7: test report

Package: `plainkit-wally` (x86_64 and aarch64). Image, used unmodified and pulled from Docker Hub:
`poliuscorp/wally:2.5.6` (the project's own multi-arch image, Wally: MIT).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the image is pulled, the container is created and started. Wally was
used from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. The household
in the tests and screenshots is made up: two people (Sam and Alex), invented shops ("Corner Market", "Green
Grocer"), amounts and recurring items.

## Packaging notes

- One container, `1000:1000` (upstream's image runs as root, nginx on port 80), all capabilities dropped,
  `no-new-privileges`, read-only root file system, `/tmp` is a tmpfs. The data is in `data/` (`/wally/data`).
- nginx: at each start a main config is written to `/tmp/nginx` (no `user` line, pid and temp files in `/tmp`, error
  log to the container log) and upstream's site config is used with `listen 8080` instead of 80. The start stops
  with a message if this ever does not apply to a later image. The API's CORS headers (upstream allows
  `http://127.0.0.1:5500` with credentials, a setting for its own development) are not passed on.
- Sign-in: upstream starts with sign-in off. Until the first visitor has gone through the setup, anybody who can
  reach Wally can use it and choose the password. Here the household is created on the first start, before the web
  server starts, from `login/login.txt` (644, a random password is written when the file is missing): the first
  person (`Name`) and the household password (bcrypt, as upstream stores it), with sign-in on. Later starts do not
  read the file again, the names and the password are changed in Wally.
- Forgotten password: upstream's way is a command that turns sign-in off for everybody. Here the login file is
  used: a new password and a line `Reset: yes`, then a restart. The household password is replaced, all sessions
  are ended, two-step sign-in is turned off, the line becomes `Reset: done`. With encryption on (only possible
  over HTTPS) the reset is refused with a message, as the password is the key to the data there.
- Nothing else changed. Wally has no update check or telemetry and connects to no bank.

## Results (x86_64)

| Test | Result |
|---|---|
| Fresh install: `login/login.txt` written, household created with sign-in on, healthy after 15 s. Processes (sh, uvicorn, nginx master and workers) uid 1000, CapEff 0, NoNewPrivs 1. Writing to `/wally` fails (read-only root) | PASS |
| Before signing in: transactions, people, sign-in settings and backups are 401. Wrong password 401, the file's password signs in (also in the browser). Upstream's first-visit setup is never shown | PASS |
| Second person added, currency changed, 32 expenses (own and shared, split evenly), 5 recurring items (rent and internet shared, two salaries, a subscription: the due ones are added by the server), budgets for the month, groceries and food. Summary, transactions, budget, recurring and settings pages | PASS |
| API key (read): reading transactions works, writing, backups and sign-in settings are 403, a wrong key 401 | PASS |
| Backup made and downloaded (signed in), the download without signing in is 401, `..` in the name is refused, nightly backups kept in `data/backups` | PASS |
| CORS: a preflight from `http://127.0.0.1:5500` gets no `Access-Control-Allow-*` headers | PASS |
| Password changed in Wally: the new one works, the old one 401. File edited later without `Reset`: ignored. Reset with the file: the new password works, the earlier password and all sessions 401, the file says `Reset: done`, a restart changes nothing more | PASS |
| Login file with a bad password (`short`, with a space) or an empty name: the message, the app does not start until the file is fixed, nothing is created. Custom name `Kim Lee` on a fresh install: that person is created. An existing database with the marker removed: the file is not used for it | PASS |
| Browser: signed out and signed in (all pages) it contacts only the app's host. No outgoing connections from the container during a 60 s watch | PASS |
| No passwords or API keys in the logs | PASS |
| `docker restart`: answering after 4.7 s, sessions kept. `docker kill` then start: 3.4 s. `docker stop` 1.4 s (exit 0). Compose down and up: 3.8 s, data kept | PASS |
| Memory: about 80 MB. Image: about 33 MB download, 98 MB unpacked | PASS |

## aarch64

The arm64 image (`docker image inspect` reports arm64) was installed the same way under QEMU user-mode emulation from
a fresh, empty data directory: healthy after 64 s, `uname -m` aarch64, uid 1000, CapEff 0. The app's address was asked
twice a second during the start: the first answer (26 s) came after the household had been created. Wrong password 401, sign-in with
the file's password, a transaction added and listed, CORS headers not passed on, then a reset with the file worked
(new password signs in, the earlier session is refused, `Reset: done`).

## Notes for users

- End-to-end encryption needs Wally at an `https://` address (browsers only encrypt on secure pages). Over
  `http://NAS-IP:18233` it is not offered, and the data is kept unencrypted on the NAS like in other apps.
- API keys made in Settings stay valid after a password reset: remove them there if needed.
