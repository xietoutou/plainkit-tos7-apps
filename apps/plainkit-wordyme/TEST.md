# WordyMe 1.4.0 for TOS 7: test report

Package: `plainkit-wordyme` (x86_64 and aarch64). Image, used unmodified and pulled from Docker Hub:
`teamcoderz/wordyme:1.4.0` (the project's own image for amd64 and arm64, AGPL-3.0).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
first-level data directories are owned by 1000:1000, then the image is pulled, the container is created and started.
aarch64 ran under QEMU. The app was used from a browser (headless Chromium) through the published port over plain
HTTP with a host name that is not localhost, the way it is opened on a NAS.

## Packaging notes

- One container, `user: 1000:1000`, read-only root file system (`/tmp` on tmpfs), all capabilities dropped,
  `no-new-privileges`. It listens on 8080 inside, 18259 on the NAS.
- Upstream gives its only account to the first visitor who signs up. On a NAS anybody on the network could do that
  first. Before the server listens, the start script runs the database migrations and creates the account with
  WordyMe's own sign-up function, with the email address and a random 20-character password in `login/login.txt`.
  The file is written before the account, so an interrupted first start cannot lose the password. If there is no
  account, the server does not start.
- WordyMe has no page to change the email or password. The script compares `login/login.txt` with the account on each
  start and updates it when they differ (all sessions are then deleted). A missing file, a wrong email address or a
  password shorter than 8 characters leaves the account as it is and writes a log line.
- `config/auth-secret` (64 hex characters, required by upstream to sign sessions) is generated at the first start.
- `TRUST_HOST=true` (upstream's compose default) accepts the address the browser uses, but the Origin has to match
  the Host. `UPDATE_CHECK=false`: no request to api.github.com, new versions come through the App Center.
- `umask 077`: database, notes, attachments, `login.txt` and `auth-secret` are 600, folders 700.
- Healthcheck: `/api/health/ready`, which also checks that the database can be written.

## Results

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` (both architectures) | check passed |
| First start | healthy after 5 seconds (x86_64), 34 seconds (aarch64, QEMU). uid 1000, `CapEff` 0, writing to `/app` fails (read-only) |
| Sign-up | `/api/auth/sign-up/email` answers 400 "Signup is disabled", `/signup` leads to the sign-in page. The account cannot be deleted in the app (upstream's delete call answers 404), so sign-up does not open again |
| Sign-in | right password 200, wrong password 401, more attempts within 10 seconds 429, request from another origin 403, HTTPS domain through a reverse proxy 200 |
| Without signing in | documents, settings, backup export and `/storage/` answer 401. `/local.db` returns the web page, not the database |
| Change the sign-in | new email and password (with quotes and spaces, Windows line ends) work after a restart, the old password answers 401, old sessions are signed out. Short password or missing file: the account stays, log line written |
| Notes | created, edited, saved and reopened: headings, table, lists, quote, code block, formula, picture. 12 edits typed directly after a save were all there after a reload. Folders, full-text search, history with 3 versions |
| Attachments | upload 201 and download 200, an 11 MB file is refused with 413 (upstream limit 10 MB) |
| Backup | exported the workspace, deleted a note with a picture, restored the file: all 8 entries and the picture are back |
| Restart, stop, kill | a restart keeps the session and the notes. `docker stop` 0.6 seconds (x86_64) and 0.5 seconds (aarch64), exit code 0. Sign-in works after `docker kill` and start. `auth-secret` stays the same |
| Outbound connections | browser: only the NAS address during the whole test. Server: no connection in 40 seconds of watching while idle |
| Memory | about 110 MB after the start, about 180 MB in use |

## Notes for users and reviewers

- The diagram editor opens `embed.diagrams.net` in the browser, embedded videos and web pages come from their sites,
  and the API reference page `/api/docs` loads a script from `cdn.jsdelivr.net`. The description and the README say so.
- One account only: this is upstream's design, not a limit of the package.
- Data: `DockerAppData/plainkit-wordyme` (`storage`, `login`, `config`).
- License: AGPL-3.0 (`LICENSE`). WordyMe is a trademark of TeamCoderz Ltd (`NOTICE`): the icon was drawn for this
  package (an open book with a bookmark) and the author field says that the package is not affiliated with them.
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues
