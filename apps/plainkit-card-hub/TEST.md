# Card-Hub 3.2.0 for TOS 7: test report

Package: `plainkit-card-hub` (x86_64 only: upstream publishes an amd64 image only). Image, used unmodified and
pulled from Docker Hub: `allornothing/card-hub:3.2.0` (the project's own image, Card-Hub: MIT).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the image is pulled, the container is created and started.
Card-Hub was used from a browser outside the Docker host's network, through the published port over plain HTTP.
Test data: ten cards of made-up players and made-up card games, with front pictures drawn by a script for this
test, plus one card made in the browser form.

## Packaging notes

- Upstream makes the first account (named by `AUTH_USERNAME`) without a password and prints a one-time setup code
  to the container log, which the owner then enters on the sign-in page. Here the first start sets the password
  from `config/login.txt` before the server starts, through upstream's own database module and password hashing
  (argon2id), so nobody has to read the log. The file is made on the first start (600, Username `admin` and a
  random password). It is checked first (username 3 to 64 letters, digits, dots, dashes or underscores, password
  12 to 128 characters without spaces as upstream requires, Windows line ends and trailing spaces are fine). A
  wrong file or a failure stops the start with a message and the port stays closed. After that the account lives
  in Card-Hub and `login.txt` is not read again. Upstream's own recovery (`node src/cli.js reset-password`, then
  the setup code from the log) still works.
- The server has no signal handler and, as process 1, ignores SIGTERM (`docker stop` waited the full grace time
  and killed it). The start command adds a handler that closes the database and exits.
- `TRUSTED_PROXIES` stays empty, so clients on the LAN cannot set their own address with forwarded headers (sign-in
  rate limits).
- The container runs as `1000:1000`, with all capabilities dropped, `no-new-privileges`, a read-only root file
  system and `/tmp` a tmpfs. The image's entrypoint (which only drops root) is not used.

## Results (x86_64)

| Test | Result |
|---|---|
| Fresh install: healthy after about 10 s, "admin account admin is ready", no setup code in the log. Process uid 1000, CapEff 0, process 1 is node. Writing to `/app`, `/etc` and `/usr` fails. `login.txt`, `cardhub.db`, `totp.key`, pictures and backups 600 | PASS |
| Sign-in in the browser with the file's login: dashboard with totals by category. Wrong password 401, API without a session 401, a cross-origin write 403 | PASS |
| Ten cards made through the API with pictures uploaded, one card made in the browser form (plain HTTP on an IP address). Collection grid, card page, grading page with two submissions, a sale (realized profit on the dashboard) | PASS |
| Read-only share link for two cards opened signed out: both cards with pictures, nothing else | PASS |
| Export: Excel, CSV, PDF, PDF with photos and labels all downloaded. Backup made from the API, listed, file in `data/backups` | PASS |
| Second account added by the admin with a temporary password: must change it at first sign-in (done, 204), sees an empty collection of its own, admin settings refused (403) | PASS |
| Card look-up (Magic) through the server: results from Scryfall | PASS |
| Password changed in Card-Hub, restarted: old password 401, new 200. `login.txt` edited afterwards: ignored, the account keeps its password. Upstream's `reset-password` command, then the new setup code from the log entered from the LAN: password set, sign-in 200 | PASS |
| Fresh installs with a bad `login.txt` (username `ad`, `admin user`, `bad/name`, password 11 characters, password with spaces): message in the log, port closed, no database made. Username `Pete.R_2` with password `Fine"$%&\-Pass9`, and a file with Windows line ends and trailing spaces: account set, sign-in 200 | PASS |
| No password or key in the logs or in `docker inspect` | PASS |
| Browser: only the app's host on the pages used (dashboard, collection, card, grading, scan, reports). Container: no outside connections during a 130 s watch from a restart | PASS |
| `docker stop` 0.47 s, exit 0. SIGINT exit 0. Killed, then started: healthy after about 6 s. Compose down and up: cards, pictures and accounts kept | PASS |
| Memory: about 45 MB idle. Image: about 630 MB | PASS |
