# Tududi for TerraMaster TOS 7

Docker app package of [Tududi](https://github.com/chrisvel/tududi) for the TOS 7 App Center.
Upstream project: https://github.com/chrisvel/tududi (MIT license). Images: `chrisvel/tududi:2.1.7`, `postgres:16.16-alpine3.25`, `alpine:3.25.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon is the upstream tududi logo (public/icon-logo.png), traced into a plain vector SVG because upstream ships it only as PNG.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Tududi, MIT license, source code at https://github.com/chrisvel/tududi.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `13002` | Web UI access (container port mapped to host port 13002) |
| File System: `DockerAppData/plainkit-tududi/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-tududi/`:

- `login -> /login (admin-password.txt: the first admin password, created on first start)`
- `secrets -> /secrets (random database password and session secret, created on first start, owner-only)`
- `db -> /var/lib/postgresql/data (PostgreSQL database with all tasks, projects and notes)`
- `uploads -> /app/uploads (attachments and profile pictures)`
- `backups -> /app/backups (backups made from the tududi settings)`

No files are written outside the application data root.

## Screenshots

![01-login](screenshots/01-login.png)
![02-inbox](screenshots/02-inbox.png)
![03-projects](screenshots/03-projects.png)
