# Guacamole for TerraMaster TOS 7

Docker app package of [Guacamole](https://github.com/apache/guacamole-client) for the TOS 7 App Center.
Upstream project: https://github.com/apache/guacamole-client (Apache-2.0 license). Images: `guacamole/guacamole:1.6.0`, `guacamole/guacd:1.6.0`, `postgres:16.16-alpine3.25` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon is the upstream Guacamole logo (images/guac-tricolor.svg in the web application) with inline style attributes reduced to fill colours and a little padding added; shapes and colours unchanged.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Apache Guacamole, Apache-2.0 license, source code at https://github.com/apache/guacamole-client.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18093` | Web UI access (container port mapped to host port 18093) |
| File System: `DockerAppData/plainkit-guacamole/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-guacamole/`:

- `db -> /var/lib/postgresql/data (PostgreSQL 16: users, groups, connections, permissions and history)`
- `initdb -> /docker-entrypoint-initdb.d (database schema and the first-start password script, used only when the database is created)`
- `drive -> /drive (guacd: optional folder for RDP drive redirection / file transfer)`
- `secrets -> /secrets (generated database password, owner-only)`
- `login -> /login (admin-password.txt for guacadmin, generated on first start)`

No files are written outside the application data root.

## Screenshots

![01-login](screenshots/01-login.png)
![02-home](screenshots/02-home.png)
![03-ssh-session](screenshots/03-ssh-session.png)
![04-connections](screenshots/04-connections.png)
![05-users](screenshots/05-users.png)
![06-history](screenshots/06-history.png)
![07-after-reinstall](screenshots/07-after-reinstall.png)
