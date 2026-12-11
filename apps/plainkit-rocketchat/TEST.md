# Rocket.Chat 8.9.2 for TOS 7: test report

Package: `plainkit-rocketchat` (x86_64 and aarch64). Images, all multi-arch on Docker Hub:
- `rocketchat/rocket.chat:8.9.2` (the upstream project's official image, unmodified);
- `mongo:8.0.40-noble`;
- `nginxinc/nginx-unprivileged:1.31.7-alpine3.24`;
- `alpine:3.25.0`.

Environment: Ubuntu 22.04, Docker 24.0.7 / Compose v2. The install was simulated the way the App Center does it:
the data directory is owned by 1000:1000, then the images are pulled, created and started. The site was opened
from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- `plainkit-rocketchat-secrets` (alpine, read-only root, all capabilities dropped) runs once on first start and writes:
  - `secrets/mongo_password` (48 hex characters) and `secrets/mongo_keyfile` (replica-set key), both mode 600;
  - `login/admin-password.txt` (18 hex characters), the first administrator's password.
- `plainkit-rocketchat-db` runs MongoDB 8.0 as `user: 1000:1000`.
  - Rocket.Chat requires a replica set (it uses the oplog/change streams). MongoDB runs as the single-member
    replica set `rs0`; with authentication on, a replica set needs a key file, hence `mongo_keyfile`.
  - The official image's entrypoint creates the root user `rocketchat` from `MONGO_INITDB_ROOT_PASSWORD_FILE`
    when the database is new. The healthcheck logs in with that user and runs `rs.initiate()` once if the
    replica set is not set up yet; after that it only checks `rs.status()`.
  - The database port is not published. `--quiet` keeps per-connection lines out of the log.
- `plainkit-rocketchat` runs as `user: 1000:1000`. A small `sh` wrapper reads the password files, builds
  `MONGO_URL` and `ADMIN_PASS`, then runs the image's own entrypoint. `ADMIN_PASS` is only used to create the
  admin account when the database is empty.
  - `OVERWRITE_SETTING_Show_Setup_Wizard=completed` skips the cloud registration wizard.
  - Two settings are given as initial values only (users can change them later): self-registration off
    (`Accounts_RegistrationForm=Disabled`) and no automatic e-mail two-factor for new users
    (`Accounts_TwoFactorAuthentication_By_Email_Auto_Opt_In=false`), because no mail server is configured and
    new users could otherwise not sign in.
- `plainkit-rocketchat-web` (nginx, unprivileged, `user: 1000:1000`) publishes port 18098 and proxies to
  Rocket.Chat, including WebSockets. It is needed for two reasons found in testing:
  - Rocket.Chat 8 rejects the WebSocket login when the client address is unknown ("clientAddress must be
    string"; the web UI then stays on the loading screen). nginx sets `X-Forwarded-For`, and
    `HTTP_FORWARDED_COUNT=1` tells Rocket.Chat to trust one proxy.
  - Over plain HTTP, browsers do not offer `crypto.randomUUID` (secure contexts only), and the 8.x web client
    then cannot load room history. nginx serves a tiny same-origin script `/plainkit-polyfill.js` that defines
    `crypto.randomUUID` with `crypto.getRandomValues`, and adds it to the page head with `sub_filter`
    (an inline script would be blocked by Rocket.Chat's Content Security Policy). The app image is not changed.
- Version: 8.9.2 (4 December 2026) is the latest patch of the 8.9 line, which upstream still maintains. The 9.x
  major line is new (9.0.0 on 10 November, 9.1.0 on 3 December), so the package starts on 8.9 and will move to
  9.x after it has been tested the same way. Until then administrators see a "New version available (9.1.0)" banner.
- Healthchecks: Rocket.Chat and nginx `GET /api/info`; MongoDB `mongosh` replica-set status.

## Results

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` (both architectures) | check passed |
| Container user | uid=1000 for Rocket.Chat, MongoDB and nginx |
| Start-up | all containers healthy after about 2–3 minutes on first start (database migrations) |
| Database | `mongosh` without credentials is refused; with the generated password it works. Replica set `rs0` is PRIMARY. `secrets` files are mode 600 |
| Admin password | `admin`/`admin` is refused (401); `admin` with the generated password signs in (200). Sign-in page: screenshot 01 |
| First sign-in from the LAN IP | the Site URL question was answered Yes, the Unique ID dialog with Configuration update and Confirm configuration update; the dialog did not come back after reloading. Home: screenshot 02 |
| Accounts | admin created `alice` and `bob` (Administration > Users, screenshot 03). Self-registration through the API is refused (400, registration disabled) |
| Chat | Alice typed a message in #general in the web UI (screenshot 04); Bob read it. Bob uploaded `shopping-list.txt` with a comment to the private group `family` (screenshot 05) and sent Alice a direct message (screenshot 06) |
| Uninstall + reinstall (data kept) | admin and Alice sign in with the same passwords; Site URL, messages and the uploaded file (downloaded, same content) are still there (screenshot 07) |
| Logs | MongoDB logs about 50 lines a minute (replica-set housekeeping); no errors from Rocket.Chat or nginx |

## Notes for users and reviewers

- The description (`important`) explains:
  - where the admin password is and that changing it in Profile does not update the file;
  - the two first-sign-in dialogs (Site URL, Unique ID) and what to answer;
  - that self-registration is off, how to add accounts and reset passwords, and that no mail server is set up;
  - how the desktop app connects, and that mobile apps, voice/video and browser notifications may need HTTPS;
  - that only the free Community features are active.
- License: Rocket.Chat is MIT. Code in the `ee/` folders is under the Rocket.Chat Enterprise license and stays
  inactive without a license key; this package does not add a key.
- Uploaded files are stored in MongoDB (GridFS) by default. `uploads` is only used if file storage is switched to
  FileSystem with the path `/app/uploads`.
- Data: `DockerAppData/plainkit-rocketchat` (`db`, `configdb`, `uploads`, `secrets`, `login`).
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues
