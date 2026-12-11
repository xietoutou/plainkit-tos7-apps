# Hasura GraphQL Engine 2.51.9 (Community Edition) for TOS 7: test report

Package: `plainkit-hasura` (x86_64 and aarch64). Images: `hasura/graphql-engine:v2.51.9-ce` (the upstream
project's official multi-arch Community Edition image on Docker Hub, unmodified), `postgres:16.16-alpine3.25` and
`alpine:3.25.0` (Docker official images).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directory is owned by 1000:1000, then the images are pulled, created and started. The console and API were
opened from another machine through the host's LAN IP over plain HTTP, the way users open them on a NAS.

## Packaging notes

- Image choice: the `-ce` tag is the open-source Community Edition build (`/v1/version` reports
  `"server_type":"ce"`). The tags without `-ce` are Hasura's commercial build, so they are not used.
- Three containers, all `user: 1000:1000`:
  - `plainkit-hasura-secrets` (alpine, read-only, all capabilities dropped): on the first start writes the database
    password to `secrets/` (umask 077) and a random admin secret to `login/admin-secret.txt` (mode 644, readable
    with File Manager), then idles.
  - `plainkit-hasura-db` (PostgreSQL 16): password from `POSTGRES_PASSWORD_FILE`, healthcheck `pg_isready`.
  - `plainkit-hasura`: read-only root filesystem, all capabilities dropped, `no-new-privileges`, `/tmp` as tmpfs.
    A one-line wrapper exports `HASURA_GRAPHQL_DATABASE_URL` and `HASURA_GRAPHQL_ADMIN_SECRET` from the files and
    runs `graphql-engine serve`. The same database holds Hasura's metadata and is connected as the data source
    `default`. Healthcheck: `curl -fs http://127.0.0.1:8080/healthz`.
- `HASURA_GRAPHQL_ENABLE_TELEMETRY=false` (the startup log shows `"enable_telemetry":false`),
  `HASURA_GRAPHQL_DEV_MODE=false`, and `HASURA_GRAPHQL_CONSOLE_ASSETS_DIR=/srv/console-assets` so the console's own
  files are served from the image instead of Hasura's CDN.
- Memory after the tests: about 175 MB for Hasura and 30 MB for PostgreSQL.

## Results

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` (both architectures) | check passed |
| Start-up | all three containers healthy about 10 seconds after start; `id` in the app container is `uid=1000 gid=1000`; all data files are owned by 1000 |
| Access control | GraphQL requests without the admin secret and with a wrong one are refused (`access-denied`); the console shows "Error. Try again?" for a wrong secret and opens with the right one (screenshots 01, 02) |
| API | created table `plants` with `run_sql`, tracked it with `pg_track_table`, inserted two rows with a GraphQL mutation and read them back with filters and sorting |
| Console | browsed the table in the Data tab and inserted a third row with the Insert Row form ("Row inserted successfully") |
| Uninstall + reinstall (data kept) | the table stays tracked, all three rows are there in the console (screenshot 03) and through GraphQL; no error in the log apart from the deliberate request without a secret |
| Changing the secret | after writing a new secret to `login/admin-secret.txt` and restarting, the new secret works and the old one is refused |
| Outbound requests | server: a daily version check to `releases.hasura.io` (hard-coded in `CheckUpdates.hs`, no setting to turn it off; it sends only the version). Console in the browser: fonts from `fonts.googleapis.com`/`fonts.gstatic.com`, the version check to `releases.hasura.io`, news from `notifications.hasura.io` and YouTube's player script. All are listed in the description. |

## Notes for users and reviewers

- The description (`important`) explains:
  - opening `/console` with the admin secret from `login/admin-secret.txt`, and Remember on the browser;
  - that the `default` PostgreSQL database is connected, and the API address `/v1/graphql`;
  - that the admin secret gives full access, with a pointer to role permissions and JWT or webhook authentication
    for apps used by others, and how to change the secret;
  - plain http on the LAN, and VPN or HTTPS reverse proxy for internet access;
  - telemetry off and the outbound requests above;
  - that the console's "new server version" banner compares against Hasura's commercial build, while this package
    uses the Community Edition and is updated through the App Center.
- Data: `DockerAppData/plainkit-hasura` (`db`, `secrets`, `login`).
- License: Apache-2.0. The icon is the upstream brand icon (`assets/brand/hasura_icon_colour.svg`), unchanged except
  for its width and height attributes (92×96 to 245×256) so it renders at icon size.
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues
