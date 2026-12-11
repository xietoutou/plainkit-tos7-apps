# Snipe-IT 8.8.6 for TOS 7: test report

Package: `plainkit-snipeit` (x86_64 and aarch64), images `snipe/snipe-it:v8.8.6-alpine` (official
Snipe-IT image, multi-arch, Docker Hub), `mariadb:11.8.10-noble` and `alpine:3.25.0`.

Environment: Ubuntu 22.04, Docker 24.0.7 / Compose v2, install simulated the way the App Center does it
(data directory owned by 1000:1000, then pull, create, start). The site was opened from another machine
through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- Three services, all as `user: 1000:1000`:
  - `plainkit-snipeit-secrets` (alpine, read-only root, all capabilities dropped) creates random
    database passwords in `secrets/` (mode 600) on first start and keeps them;
  - `plainkit-snipeit-db`: MariaDB 11.8 with `MARIADB_PASSWORD_FILE` / `MARIADB_ROOT_PASSWORD_FILE`;
    healthcheck is the image's own `healthcheck.sh --connect --innodb_initialized`;
  - `plainkit-snipeit`: the image's `startup.sh` runs as root (chown, edits files under `/etc`,
    Apache on port 80 dropping to the `apache` user). The package runs the same steps without root:
    it creates the data folders, generates `APP_KEY` once into `data/keys/app_key` (mode 600), creates
    the Passport API keys once, runs the migrations, creates the personal-access API client once (the
    upstream image skips this, which makes "Create API key" fail with a 500), then starts the image's
    own Apache from a copy of its configuration in `/tmp` listening on 8080, logging to stdout/stderr.
- `APP_URL`: Snipe-IT pins every link and redirect to `APP_URL`, which cannot be known at install time
  on a NAS. A small PHP `auto_prepend_file` sets it per request from the `Host` header (validated as a
  host name or IP with optional port; `https` when the request came over HTTPS or
  `X-Forwarded-Proto: https`), so links work with whatever address or domain users open.
- PHP upload limit raised from 2 MB to 100 MB with `php_value` in the Apache copy.
- Email is set to Laravel's `log` mailer so nothing fails trying to reach a mail server; stated in the
  description.
- Start order: secrets healthy, then MariaDB healthy, then Snipe-IT. Healthcheck: Snipe-IT's own `/health`.
- The administrator is created by Snipe-IT's own setup wizard on first open; there is no default password.

## Results

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` (both architectures) | check passed |
| Container user | uid=1000 gid=1000 for all three services (no root, no privileged mode, no host network) |
| Start-up | all three healthy after about 35 s |
| Setup wizard | pre-flight check all green: URL, database, `.env` not exposed, production mode, storage writable, GD (screenshot 01); tables step reports nothing to migrate; admin user and site name "NAS Asset Inventory" created (screenshot 02); dashboard (screenshot 03) |
| API key | created a personal API key in the web UI (Manage API keys) and used it for the REST API |
| Assets | through the API: category, manufacturer, model, user "Jane Doe", asset `NAS-0001`; checked out to Jane Doe; a receipt file attached to the asset and stored in `data/data/private_uploads/assets/`; asset list and detail page with history and QR code (screenshots 05, 06) |
| Backup | Admin Settings > Backups > Generate Backup: 51 KB zip in `storage/app/backups` containing `db-dumps/mysql-snipeit.sql` (with the test asset), uploads and keys (screenshot 07); upload limit shown as 100M |
| Uninstall / reinstall (data kept) | healthy again after 35 s; signing in from a fresh browser works, the old API key still works, the asset is still checked out to Jane Doe, the attached file and the backup are listed, no duplicate API client created (screenshot 08) |

Notes for users and reviewers

- The description (`important`) tells users to finish the setup wizard right after installing (the first
  visitor creates the administrator), that links follow the address they open, and that email is not
  configured (administrators reset passwords under Users).
- The dashboard logs a harmless browser console error while there are no assets yet (the empty chart has
  no canvas); it is the same in upstream.
- Data: `DockerAppData/plainkit-snipeit/` with `data`, `storage`, `db`, `secrets`.
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues
