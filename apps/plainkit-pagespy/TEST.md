# PageSpy 2.4.10 for TOS 7: test report

Package: `plainkit-pagespy` (x86_64 and aarch64). Image, used unmodified and pulled from Docker Hub for amd64 and
arm64:

- `huolalatech/page-spy-web:v2.4.10`: PageSpy 2.4.10 (https://github.com/HuolalaTech/page-spy-web, MIT), the image
  published by the project (HuolalaTech) on Docker Hub: one Go program on Alpine 3.24 that serves the debugger web
  interface, its API (page-spy-api 1.11.0, MIT) and the SDK files, SQLite for the list of offline logs.

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the image is pulled, created and started. The debugger was used from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. The debugged page was a
small checkout test page written for this test (served from another origin on that machine, `127.0.0.1:18996`),
with test data only.

## Packaging notes

- One container, `plainkit-pagespy`, port 18195 to 6752. Runs as `1000:1000` with a read-only root file system,
  all capabilities dropped and `no-new-privileges`, `/tmp` on tmpfs.
- Working directory `/data` (the `data` folder): PageSpy reads and writes `config.json` there and keeps the SQLite
  database in `data/data.db` and the uploaded offline logs in `log/`. The start command sets `umask 077`, so these
  files are owner-only.
- Sign-in. Upstream has no password at all unless one is configured (`AUTH_PASSWORD` or `authConfig` in
  `config.json`), and then a single password protects the debugger. The start command (`/bin/sh` of the image):
  - writes `login/admin-password.txt` (mode 644, a `Password:` line with a random password of 27 characters and a
    note on how to change it) when the file is missing;
  - reads the Password line and stops with "PlainKit: login/admin-password.txt needs a Password line with at least
    10 characters" when it is missing or shorter (the container then restarts until the file is fixed);
  - passes it as `AUTH_PASSWORD`. PageSpy stores it in `config.json` at every start, so the file always wins.
  - `JWT_SECRET` (the key that signs the sign-in tokens, upstream generates a random one or takes it from the
    environment) is the SHA-256 of a random salt (`data/.plainkit/salt`, created once) and the password: sign-ins
    survive a restart and end, in every browser, when the password changes.
- What the password protects (upstream routes): the room list (`/api/v1/room/list`), the log lists, log download and
  log delete. Open by upstream design, because the debugged pages use them without a password: creating a room,
  joining a room by its address over WebSocket, checking a room secret, uploading offline logs, and the SDK files.
  Room addresses are random UUIDs and are only listed to signed-in users. The SDK option `useSecret` adds a secret
  per room. Whoever signs in can run JavaScript in the connected pages (the Run box of the console), that is the
  purpose of the tool and is said in the package description.
- Offline logs: upstream defaults kept, deleted after 30 days and, above 10 GB in total, the oldest first (checked
  every 10 minutes).
- Upstream behaviour kept: the debugger pages load a GitHub star badge from img.shields.io (header of every page),
  the home page shows avatars from avatars.githubusercontent.com, the documentation pages load badges from
  img.shields.io and harmony.blucas.me, and the Browser quick start page embeds a CodeSandbox example
  (codesandbox.io, Google Fonts, jsDelivr, Cloudflare) whose sample page loads the SDK from the public demo server
  pagespy.jikejishu.com. All of this is in the privacy note. Search in the documentation is local.
- Upstream quirk: opening a page other than the home page by its full path without `#` (for example `/room-list`)
  shows the home page and two scripts fail to load, the app uses hash links (`/#/room-list`). The menus and the TOS
  launcher use the right links.
- Health check: `wget` of `/` in the container (busybox of the image).

## Results (x86_64)

- Fresh install: healthy after 10 s (pull excluded). The log shows "PlainKit: new password in
  login/admin-password.txt" and the upstream start lines (SQLite at `data/data.db`). The package's compose file and
  the tested one are identical (paths aside).
- Anonymous API calls: room list, log list, log group list and `auth/status` answer 401. Wrong password: "Incorrect
  password". The file password gives a token (24 hours), the room list then answers 200. A token with a changed
  signature: 401.
- Browser (LAN address): Debugging > RT Debug shows "Access Authentication". A wrong password stays on the form,
  the file password opens the list of connections.
- Debugging: the test page loaded `http://<LAN IP>:18195/page-spy/index.min.js` and created a room ("Checkout test
  page", project demo-shop). In the debugger: Console with the log, info, warning and error lines of the page and
  objects, Network with the SDK file, the room creation, a `fetch` of `/cart.json` (200) and a `POST /pay` (402),
  Page with a live copy of the page, Storage with the local storage entry, System with the device details. Running
  `document.title` in the console returned "Checkout test page".
- Offline logs: an anonymous upload (`/api/v1/log/upload`, what the SDK does) is stored in `log/`. Anonymous list,
  download and delete: 401. With a token: listed, downloaded (same content) and deleted.
- Restart (`docker compose restart`): stop in about 0.5 s, healthy again after 10 s, the token from before the
  restart still works.
- Password changed in the file, restart: the old password is refused, the new one works, the token from before is
  refused (401).
- Password of 5 characters: the container stops with the PlainKit line above and restarts until the file is fixed,
  the old password does not come back.
- File deleted, restart: a new random password is written and works.
- Uninstall (data kept) and install again: healthy after 10 s, password and data kept, no PlainKit line.
- Logs: neither the password nor the salt in the container log. `config.json`, the database, the logs and
  `data/.plainkit` are owner-only (600, folders 700).
- Processes: `/app/main` as uid 1000 (PID 1, the shell `exec`s it).
- Memory: about 13 MB.
- Network: connections of the container sampled every 5 s for 60 s, with a debugger open: only loopback
  connections inside the container (its own RPC and the health check). Requests of the browser to other sites
  during the debugging test: only the GitHub star badge from img.shields.io.

## Results (aarch64, QEMU)

Same compose file with the arm64 image (`docker image inspect` gives arm64, `uname -m` aarch64).

- Fresh install: healthy after 9 s, the same PlainKit and upstream start lines as on x86. uid 1000, `CapEff` 0.
- The file password gives a token, the SDK file is served.
- The same browser test as on x86: the test page shows up as a connection, Console, Network, Page, Storage and
  System show the same data.

## Screenshots

1. `01-sign-in.png`: the password form of the debugger.
2. `02-connections.png`: the list of connections with the test page.
3. `03-console.png`: console of the test page (log, info, warning, error, objects).
4. `04-network.png`: network requests of the test page.
5. `05-page.png`: live copy of the test page.
6. `06-storage.png`: local storage of the test page.
