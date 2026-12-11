# Odoo for TerraMaster TOS 7

Docker app package of [Odoo](https://github.com/odoo/odoo) for the TOS 7 App Center.
Upstream project: https://github.com/odoo/odoo (LGPL-3.0 license). Images: `alpine:3.25.0`, `postgres:16.16-alpine3.25`, `odoo:19.0-20261203` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon is drawn for this package: the circle mark from the upstream Odoo logo (addons/web/static/img/odoo_logo.svg) in white on Odoo's purple (#714B67).

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Odoo Community, LGPL-3.0 license, source code at https://github.com/odoo/odoo.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18092` | Web UI access (container port mapped to host port 18092) |
| File System: `DockerAppData/plainkit-odoo/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-odoo/`:

- `db -> /var/lib/postgresql/data (PostgreSQL 16 data)`
- `data -> /var/lib/odoo (Odoo file store: attachments, images, sessions)`
- `addons -> /mnt/extra-addons (optional custom modules, empty by default)`
- `secrets -> /secrets (generated database password, readable only by the app user)`
- `login -> /login (master-password.txt for Odoo's database manager, generated on first start)`

No files are written outside the application data root.

## Screenshots

![01-create-database](screenshots/01-create-database.png)
![02-home](screenshots/02-home.png)
![03-contacts](screenshots/03-contacts.png)
![04-contact-form](screenshots/04-contact-form.png)
![05-apps](screenshots/05-apps.png)
![06-after-reinstall](screenshots/06-after-reinstall.png)
