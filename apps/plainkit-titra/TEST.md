# titra 1.2.1 for TOS 7: test report

Package: `plainkit-titra` (x86_64 and aarch64). Images, all multi-arch on Docker Hub:
- `titraio/titra:v1.2.1` (the upstream project's official image);
- `mongo:8.0.40-noble`;
- `alpine:3.25.0`.

Environment: Ubuntu 22.04, Docker 24.0.7 / Compose v2. The install was simulated the way the App Center does it:
the data directory is owned by 1000:1000, then the images are pulled, created and started. The site was opened
from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- `plainkit-titra-secrets` (alpine, read-only root, all capabilities dropped) writes a random 48-hex-character
  MongoDB password to `secrets/mongo_password` (mode 600) on first start.
- `plainkit-titra-db` runs MongoDB 8.0 as `user: 1000:1000`.
  - The official image's entrypoint creates the root user `titra` from `MONGO_INITDB_ROOT_PASSWORD_FILE` when the
    database is new, and authentication is on from then on.
  - The database port is not published; only titra reaches it on the app's own network.
  - `--quiet` keeps the per-connection log lines out of the log.
- `plainkit-titra` runs as `user: 1000:1000` (the image's `node` user).
  - titra reads the database address only from `MONGO_URL`. A one-line bash wrapper builds it from the password
    file, then runs the image's own entrypoint.
  - `ROOT_URL` is set to `http://localhost:18097`. The browser connects to the server relative to the page, so
    the app works from any address; the test used the host's LAN IP.
- Port 3000 is published as 18097.
- Healthchecks:
  - titra: an HTTP request to `/` with the image's Node.js;
  - MongoDB: `mongosh` ping.

## Results

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` (both architectures) | check passed |
| Container user | uid=1000 for titra and MongoDB |
| Start-up | all three containers healthy in about 35 seconds |
| Database password | `mongosh` without credentials is refused ("requires authentication"). With the user `titra` and the generated password it works |
| First account | the sign-in page (screenshot 01) has a Register link. The first account registered, `owner@home.lan`, is administrator (`isAdmin: true`) |
| Time tracking | created the project "Website redesign" (customer "Bakery Miller", rate 60) and logged 2.5 h "Homepage layout" and 1.25 h "Contact form" through the Track time form. Details lists both entries with a 3.75 h total (screenshot 02). Overview shows the totals, turnover and charts (screenshot 03) |
| Accounts | the administrator created the account `sam@home.lan` (Administration > Users, screenshot 04) |
| Registration switch | after ticking "Disable new user registration?" and saving, the Register link is gone (screenshot 05). A sign-up request sent directly from the browser console was still **accepted**: titra only hides the link. This is stated in the description, which tells users to keep the app on the home network and delete unknown accounts under Users |
| Separate data | Sam signs in (not administrator) and logs 3 h on his own project "Garden shed". He sees his entry and none of the owner's (screenshots 06, 07) |
| Uninstall + reinstall (data kept) | the owner (still administrator) and Sam sign in with the same passwords, and all time entries are still there (screenshot 08) |

## Notes for users and reviewers

- The description (`important`) explains:
  - that the first registered account becomes administrator;
  - how to add accounts and turn off registration, and what that switch does not do;
  - that each account sees only its own and shared projects;
  - that e-mail (password reset) is not set up.
- Data: `DockerAppData/plainkit-titra` (`db`, `configdb`, `secrets`).
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues
