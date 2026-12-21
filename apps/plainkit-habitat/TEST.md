# Habitat 1.8.1 for TOS 7: test report

Package: `plainkit-habitat` (x86_64 only: the project publishes its image for amd64 only). Images, used unmodified
and pulled from Docker Hub: `carlnewton/habitat:1.8.1` (the project's own image, Habitat: AGPL-3.0),
`postgres:18.7-alpine3.25` (PostgreSQL License) and `alpine:3.25.0`.

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the images are pulled, the containers are created and started.
Habitat was used from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.
All names, addresses, posts and photos in the tests and screenshots were made up for this test (the photos are
drawings made for it). The map shows OpenStreetMap tiles.

## Packaging notes

- Five containers, all `1000:1000` (PostgreSQL too), all capabilities dropped, `no-new-privileges`, read-only root
  file system except PostgreSQL's:
  - `plainkit-habitat-secrets` creates the database password, the application secret and the encryption key in
    `secrets/` (owner-only) on the first start, then idles.
  - `plainkit-habitat-db` (PostgreSQL 18, as upstream's compose file).
  - `plainkit-habitat-init` (Habitat image) runs the migrations at every start and applies the login file. On the
    first start it also does the first two steps of Habitat's setup wizard (language English, the admin account
    from the login file): upstream's wizard lets the first visitor create the admin account, so an app that is
    reachable on the LAN is never open for a stranger to claim. The admin then signs in and does the other steps
    (area on the map, categories, photo storage, mail server).
  - `plainkit-habitat` (Habitat image, port 8080 published as 18226): upstream's FrankenPHP (Caddy with PHP in
    worker mode, 4 workers). The image gives the binary the file capability to bind low ports, which the kernel
    refuses without capabilities, so it is started through the program loader. Upstream's Caddyfile is copied to
    `/tmp` with the site address set to `:8080` (plain HTTP), Caddy's admin endpoint is off and its access log only
    shows warnings. `/app/var` (cache and sessions) is a tmpfs, members stay signed in through Habitat's
    remember-me cookie.
  - `plainkit-habitat-worker` (Habitat image) runs Habitat's scheduled tasks with Symfony Messenger, as upstream's
    worker: e-mail digests every minute and every morning, removal of unused photos every hour, expiry of old
    moderation logs every night.
- Habitat puts `SERVER_NAME` in the links of its e-mails (address check, password reset, digests) and on the About
  page. Upstream uses it as the Caddy site address too, a public domain with HTTPS. Here it holds the Address line
  of the login file (default `http://NAS-IP:18226`), so the links point to the address users open.
- Photos are stored in `uploads/` (the Local choice of the setup wizard), originals and thumbnails.
- Login file `login/admin-password.txt` (644): Email `admin@example.com`, a random Password, Username `admin` and
  Address. When the file changes, the helper sets the password (bcrypt, cost 13, as Habitat) of the account with
  that e-mail address and makes it a verified super admin, creating it with the Username if needed. Its
  remember-me cookies stop working. The helper keeps a hash of the applied file (owner-only) to apply it only once.
- Browsers give the position only on HTTPS pages (or localhost), so on plain HTTP Nearby stays empty and the locate
  buttons do nothing. Places are set by clicking the map, which works. This is said in the description.
- Everything else is upstream's default (sign-ups off, they need a mail server first).

## Results (x86_64)

| Test | Result |
|---|---|
| Fresh install: all five containers healthy about 30 s after creation (images already pulled), migrations run, setup steps 1 and 2 done, login file applied. uid 1000, CapEff 0, NoNewPrivs 1 in all processes. `secrets/` owner-only | PASS |
| Sign-in with the login file works in the browser from the LAN IP and opens the remaining setup steps: area on the map, categories (all suggested ones chosen), photo storage Local, mail server skipped, then the admin dashboard. A wrong password is refused | PASS |
| Posts: four posts with a photo each (uploaded into `uploads/`, original and thumbnail) and a place clicked on the map, in four categories. Home feed, post pages with the photo and the map, comments from two accounts, category pages, notifications, RSS feed | PASS |
| Admin dashboard: overview, settings with the map, categories, announcements, user registration, mail, moderation pages (posts, comments, users, reports, blocked e-mail addresses), moderation log | PASS |
| Mail: with a test SMTP server set in Admin dashboard, Mail, the test e-mail arrives. Forgot password sends an e-mail whose link uses the Address line, the link opens the reset page and the new password works | PASS |
| Scheduler: the worker consumes the schedule, the every-minute digest task runs and is handled without errors | PASS |
| The browser contacts only the app's host on all pages (signed in and signed out), except tile.openstreetmap.org for the map tiles | PASS |
| `/.env`, `/index.php`, `/uploads/` 404 | PASS |
| Restart of the whole app: answering again after about 7 s, session kept (remember-me), a password set by the reset link kept, nothing applied again | PASS |
| Password changed in the file, restart: the new password works, the old one is refused and the session opened before is signed out | PASS |
| A different address in the file with a new Username: that super admin is created, verified, and can sign in. With a Username already taken by another account: the helper stops with the message, the app keeps running with the accounts it has | PASS |
| Invalid login file (password too short): the helper stops with the message. Address line removed: the default address is used. Login file deleted: a new one with a new random password is written and applied, sign-in with it works | PASS |
| No password, database password, application secret or encryption key in the container logs | PASS |
| `docker kill` then start: Habitat answering after 6 s, PostgreSQL after 2.4 s (Habitat reconnects), worker healthy after 6 s. All containers started at once (as after a NAS restart): answering after 5.7 s, all healthy. Compose down and up: answering after 28 s, data and photos there. `docker stop` 0.5 to 0.7 s, all exit 0 | PASS |
| Connections: during a 150 s watch (scheduler runs every minute) only the connections to PostgreSQL and the incoming browser connections. Habitat connects to the mail server only when one is set | PASS |
| Memory: Habitat about 190 MB, worker 41 MB, PostgreSQL 28 MB, helpers under 7 MB, about 270 MB in all. Image: 304 MB download, 948 MB unpacked | PASS |

## Screenshots

`screenshots/`: 01 the home feed, 02 a post with its place on the map and comments, 03 a new post with a place
clicked on the map, 04 the admin settings with the area on the map, 05 the admin dashboard, 06 the categories,
07 the About page.
