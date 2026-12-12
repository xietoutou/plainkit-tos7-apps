# GLPI for TerraMaster TOS 7

Docker app package of [GLPI](https://github.com/glpi-project/glpi) for the TOS 7 App Center.
Upstream project: https://github.com/glpi-project/glpi (GPL-3.0-or-later license). Images: `glpi/glpi:12.0.3`, `mariadb:11.8.10-noble` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a computer screen with a list and a ticket). It is not the GLPI logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: GLPI, GPL-3.0-or-later license, source code at https://github.com/glpi-project/glpi.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18152` | Web UI access (container port mapped to host port 18152) |
| File System: `DockerAppData/plainkit-glpi/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-glpi/`:

- `glpi -> /var/glpi (config with the database settings and glpicrypt.key, files with documents, pictures, sessions and cache, marketplace with downloaded plugins, logs)`
- `db -> /var/lib/mysql (MariaDB database with assets, tickets, users and settings)`
- `secrets -> /secrets (database passwords, generated on the first start)`
- `login -> /login (first password of the user glpi, and the place for the reset-admin-password file)`

No files are written outside the application data root.

## Screenshots

![01-dashboard](screenshots/01-dashboard.png)
![02-ticket](screenshots/02-ticket.png)
![03-computers](screenshots/03-computers.png)
