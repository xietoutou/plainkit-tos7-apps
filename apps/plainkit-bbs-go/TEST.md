# BBS-GO 4.4.10 for TOS 7: test report

Package: `plainkit-bbs-go` (x86_64 only: `mlogclub/bbs-go:4.4.10`, the project's own image on Docker Hub, which is
published for amd64 only). The image is used unmodified (bbs-go: GPL-3.0).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the image is pulled, created and started. BBS-GO was used from another
machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. All posts, users and images in the
screenshots were made up for this test.

## Packaging notes

- One container. The image starts the Go API (127.0.0.1:8082 inside the container) and the server-side rendered web
  front end, which listens on 18211 (`PORT`) and passes `/api` and `/res` to the API. Only 18211 is published.
- Database: SQLite (`data/bbs-go.db`, chosen by the package at install). Upstream also offers MySQL and PostgreSQL,
  SQLite needs no second container.
- Runs as `1000:1000` with a read-only root file system, all capabilities dropped, `no-new-privileges` and `/tmp` on
  tmpfs. The upstream entrypoint is not used: it expects a writable `/app` (bbs-go writes `bbs-go.yaml`, its setup
  token, the database and uploads next to its working directory). The start command runs the API with `data/` as
  working directory, links `data/res/images` to the image's built-in logos, avatars and badges, and starts the web
  front end from `/app`, as upstream does.
- SQL logging is set to `silent` in the new `bbs-go.yaml` (upstream `warn` prints every "record not found" lookup as
  an error on each page view). Application errors are still logged.
- Sign-in. Upstream asks the first visitor to run the install wizard (protected by a one-time setup token printed in
  the log) and create the owner account. The package does it instead:
  - `login/admin-password.txt` (mode 644, Username `admin`, random 23-character password) is written when missing.
    A missing or invalid line stops the start with a message.
  - First start: the install API is called with SQLite, site title BBS-GO, English and the account from the file,
    which becomes the Owner (super administrator).
  - Later, when the file differs from the last applied one (sha256 in `data/.plainkit/applied`): before the API
    starts, the account's password is cleared (the account is created as Owner when the user name is new) and a
    sign-in token valid for ten minutes is added to the database. The API's own `user/set_password` call then sets
    the password (bcrypt) and the token is signed out. The password is never passed on the command line or stored
    anywhere but the login file.
- Health check: the site answers on 18211 with `installed: true` and the login file has been applied.

## Results (x86_64)

| Test | Result |
|---|---|
| Fresh install: healthy after 10 s, uid 1000, CapEff 0, NoNewPrivs 1, only bind mounts | PASS |
| `login/admin-password.txt` created (mode 644). Sign-in with it works (Owner role), the admin console opens | PASS |
| A wrong password is rejected ("Incorrect username or password") | PASS |
| The install API refuses a second install ("System already installed"), anonymous calls to `/api/admin/...` are refused | PASS |
| Sign-up of a member (Mia Lopez): account created, the member can post topics and comments, the admin console shows 403 and admin API calls are refused | PASS |
| Topics with tags created, comment added, search finds a topic, image upload stored in `data/res/uploads` and served back | PASS |
| Built-in images (`/res/images/logo.png`, avatars) served, `/res/../bbs-go.yaml` and encoded variants return 404 | PASS |
| Password line changed, restart: healthy after 6 s, the new password works, the old one is rejected, the temporary token is signed out | PASS |
| New Username line (head_mod): created as a second Owner, both Owners keep their roles | PASS |
| Invalid login file (password too short): the start stops with the message. With the file fixed it is healthy again after 15 s | PASS |
| No password from the login file in the container log, `logs/` or `data/` (checked for three passwords) | PASS |
| Restart: stop 2 s, healthy 6 s, data kept. `docker kill` then start: healthy after 6 s. Compose down and up with data kept: healthy after 6 s, all topics there | PASS |
| Files in `data/` 600 / 700 (umask 077), login file 644 | PASS |
| Memory about 90 MB after use, image 500 MB (128 MB download), data 47 MB (mostly the ip2region database) | INFO |

## aarch64

Not packaged: `mlogclub/bbs-go` has no arm64 image on Docker Hub (every tag of 4.4.10 is amd64 only).

## Outside services

On the first start the API downloads the free ip2region database (`ip2region_v4.xdb` and `ip2region_v6.xdb`, about
48 MB) from github.com into `data/res/uploads` to show the region of each poster. After that, watching the
container's TCP connections during a restart and while browsing showed no connection to any address outside the
host. The pages load nothing from other hosts (checked with the browser for every page in the screenshots). E-mail
(SMTP), cloud storage for uploads and sign-in with WeChat, Google, GitHub or OIDC are only used when an Owner sets
them up in the admin settings.

## Known limits

- The sign-in and sign-up forms always show a captcha (turn the picture upright with a slider). This is upstream
  behavior and cannot be turned off.
- As upstream, visitors can read the forum and register. There is no separate switch for sign-up: turning off
  password sign-in under Settings, Login closes it (Owners can still sign in with a password).
- E-mails (password reset, notifications) need an SMTP server in the admin settings. Until then sending them fails
  and the admin overview counts them as failed e-mails.
