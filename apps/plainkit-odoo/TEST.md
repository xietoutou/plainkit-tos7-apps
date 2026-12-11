# Odoo 19.0 Community for TOS 7: test report

Package: `plainkit-odoo` (x86_64 and aarch64). Images, all multi-arch on Docker Hub:
- `odoo:19.0-20261203` (Docker Official Image);
- `postgres:16.16-alpine3.25`;
- `alpine:3.25.0`.

Environment: Ubuntu 22.04, Docker 24.0.7 / Compose v2. The install was simulated the way the App Center does it:
the data directory is owned by 1000:1000, then the images are pulled, created and started. The site was opened
from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- Three services, all as `user: 1000:1000`:
  - `plainkit-odoo-secrets` (alpine, read-only root, all capabilities dropped) creates two files on first start:
    - the PostgreSQL password, 64 hex characters, in `secrets/` with mode 600;
    - Odoo's master password (database manager), 24 hex characters, in `login/master-password.txt`.
  - `plainkit-odoo-db`: PostgreSQL 16 with `POSTGRES_PASSWORD_FILE`, `PGDATA` in a subfolder, healthcheck `pg_isready`.
  - `plainkit-odoo`: the official image. On every start a small entrypoint writes `/tmp/odoo.conf` (tmpfs, mode
    600) from the two files, then runs the image's own `/entrypoint.sh odoo`. The settings are database host/user,
    `data_dir`, `admin_passwd` and `list_db`, so nothing is hard-coded in the compose file. The healthcheck is
    `GET /web/health`.
- `addons` is mounted at `/mnt/extra-addons` for optional custom modules. While it is empty, Odoo logs a
  harmless "invalid addons directory" warning and uses its built-in modules.
- No database is created automatically. The first visitor sees Odoo's database manager, which is protected by the
  master password from `login/master-password.txt`.

## Results

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` (both architectures) | check passed |
| Container user | uid=1000 for all three containers |
| Start-up | all three healthy in about 40 seconds |
| Database manager | entered the generated master password; created database `homelab` with an admin email/password, country Thailand, no demo data, in 22 seconds (screenshot 01); logged in with that email/password (screenshot 02) |
| Wrong master password | creating a database is refused with "Database creation error: Access Denied"; no database is added |
| Install an app | installed Contacts with `button_immediate_install` (what the Install button calls); its state is `installed` (screenshot 05 shows the Apps list) |
| Create records | created the company "Home Lab Supplies Co." with a logo image, email, phone and city, plus a child contact "Somchai P." (screenshots 03, 04) |
| File store | the logo image is served from `/web/image` (200, image/png), so attachments in `data/filestore` work |
| Uninstall + reinstall (data kept) | the database, the installed module, both contacts and the logo image are still there; logging in works with the same password (screenshot 06) |

## Notes for users and reviewers

- The description (`important`) explains:
  - where the master password is and how to change it (edit the file, restart);
  - that the email/password chosen when creating the database is the login;
  - that apps marked "Upgrade" are Odoo Enterprise (paid) and not included;
  - that outgoing email needs a mail server in Settings;
  - where custom modules go.
- Data: `DockerAppData/plainkit-odoo` (`db`, `data`, `addons`, `secrets`, `login`).
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues
