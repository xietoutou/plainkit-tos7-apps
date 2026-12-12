# EspoCRM for TerraMaster TOS 7

Docker app package of [EspoCRM](https://github.com/espocrm/espocrm) for the TOS 7 App Center.
Upstream project: https://github.com/espocrm/espocrm (AGPL-3.0-or-later license). Images: `espocrm/espocrm:9.3.12-apache`, `mariadb:11.8.10-noble`, `alpine:3.25.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a contact card with a check mark). It is not the EspoCRM logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: EspoCRM, AGPL-3.0-or-later license, source code at https://github.com/espocrm/espocrm.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18123` | Web UI access (container port mapped to host port 18123) |
| File System: `DockerAppData/plainkit-espocrm/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-espocrm/`:

- `html -> /var/www/html (EspoCRM files copied and installed on first start, data/config.php, uploaded files in data/upload, custom extensions)`
- `db -> /var/lib/mysql (MariaDB database: accounts, contacts, opportunities, users and settings)`
- `secrets -> /secrets (database passwords and the first administrator password, generated on first start, owner-only)`
- `login -> /login (first password of the administrator admin, and the place for the reset-admin-password file)`

No files are written outside the application data root.

## Screenshots

![01-opportunities](screenshots/01-opportunities.png)
![02-account](screenshots/02-account.png)
![03-contact](screenshots/03-contact.png)
![04-calendar](screenshots/04-calendar.png)
