# Questly 1.5.0 for TOS 7: test report

Package: `plainkit-questly` (x86_64 and aarch64). Images, used unmodified and pulled from Docker Hub:
`hansford909/questly:1.5.0` (the project's own image, Questly: AGPL-3.0) and `mongo:8.0.40-noble` (the official
MongoDB image).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the images are pulled, the containers are created and started.
Questly was used from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.
The family in the tests and screenshots is upstream's own demo content (`flask seed-demo`: the kids Ava and Noah,
starter quests and rewards), the grown-up is the package's default account.

## Packaging notes

- Two containers, both `1000:1000`, all capabilities dropped, `no-new-privileges`, read-only root file system,
  `/tmp` a tmpfs. MongoDB is not published on any port. Upstream's compose runs MongoDB without a password, here
  it has an admin user `questly` with a random password: on the first start the MongoDB container writes the
  password and the app's cookie signing key (`SECRET_KEY`, upstream's default is `dev-only-change-me`) to
  `secrets/` (600), then starts MongoDB's own entry script with `MONGO_INITDB_ROOT_PASSWORD_FILE`. The app container
  reads both at each start and exports them to the app only, so they are not in `docker inspect`. MongoDB gets 30 s
  to stop.
- First grown-up account: upstream lets the first visitor of `/setup` make it. Here it is made before the app
  starts from `config/login.txt` (644, Email `parent@questly.home` and a random password written when the file is
  missing), with the app's own `create_parent`, only when there is no grown-up yet. So `/setup` only ever redirects
  to the sign-in page. The file says that it is used only on the first start, later the email and password are
  changed in Questly (Account). The file is checked first (an email with @, a password of 8 to 128 characters),
  a wrong file stops the start with a message.
- Time zone: daily and weekly quest resets and the times shown follow `TZ`. It is read from `config/timezone.txt`
  (UTC at first) and checked at each start: an unknown name stops the start with a message (upstream would
  silently use UTC).
- Web fonts: the page template loads fonts from `fonts.googleapis.com` / `fonts.gstatic.com`. The app (about 1 MB)
  is copied to `/tmp` at each start and these lines are taken out of the copy, the browser then uses its own fonts.
  The start stops with a message if a later image no longer has them. The app runs from the copy with upstream's
  gunicorn command.

## Results (x86_64)

| Test | Result |
|---|---|
| Fresh install: both healthy after 10 s, "made the first grown-up account from config/login.txt" in the log. Both processes uid 1000, CapEff 0, NoNewPrivs 1. Writing to `/etc` and `/app` fails (read-only). `secrets/` files 600 | PASS |
| `/` 302 to `/who`, `/setup` 302 to `/login`. Wrong password stays on the sign-in page, the file's password goes to `/parent/` (Award points) | PASS |
| MongoDB without credentials: "requires authentication". With `questly` and the generated password: works | PASS |
| Pages served without any `fonts.googleapis` / `fonts.gstatic` address | PASS |
| Kid with PIN (Ava 1111): wrong PIN "That PIN wasn't right", right PIN opens the kid's home. Kid without PIN (Noah) opens at once | PASS |
| Kid taps Done! on a quest: waiting for a grown-up. Grown-up approves in Approvals: points added (55 to 58). Kid buys a reward (confirm dialog): 20 points taken (25 to 5), waiting in Approvals | PASS |
| Password changed in Account: new password works, old refused, also after a restart (login.txt is not applied again once a grown-up exists) | PASS |
| `config/login.txt` with a 5-character password before the first account: message in the log, the app does not start. File with Windows line ends: account made, signs in | PASS |
| `timezone.txt` Asia/Bangkok: `TZ` set for the app. `Mars/Olympus`: message, the app does not start. `Europe/Berlin` with Windows line end: works | PASS |
| Browser as grown-up (home, approvals, quests, family, account, shop) and as kid (home, shop, buy, stuff, theme, news): only the app's host. Both containers: no connections to other hosts during a 130 s watch with a restart, browsing and four `mongosh` health checks | PASS |
| No passwords or keys in the logs or in `docker inspect` | PASS |
| `docker restart` of the app: 5.1 s. Both: 4.4 s, kids and points kept. `docker stop` 1.3 s (exit 0 for both). `docker kill` then start: 5.2 s. Compose down and up: 5.1 s, family, points and the changed password kept | PASS |
| Memory: about 75 MB (app) and 210 MB (MongoDB). Images: about 160 MB (app) and 950 MB (MongoDB) unpacked | PASS |

## Results (aarch64)

The arm64 images of the same tags, run under QEMU (`uname -m` aarch64 in both containers, `mongod`'s ELF machine
type 0xb7, aarch64): MongoDB initialised with the generated password, the first grown-up made from login.txt, both
healthy (after about 2 minutes, each Python start takes about 5 s under the emulation), `/` 302 to `/who`, `/setup`
302 to `/login`, the file's password signs in, no web font addresses, `docker stop` 3.6 s (exit 0 for both).
The app's start period is 60 s for slower ARM NAS models.

## Notes for users

- Kids without a PIN can be opened by anyone who can open the page: give each kid a PIN if others can reach the app.
- Notifications (ntfy, Signal, Gotify, Telegram, Discord, Pushover, webhook) contact only the services a grown-up
  sets up for them.
