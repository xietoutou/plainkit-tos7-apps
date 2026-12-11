# TimeTracker for TerraMaster TOS 7

Docker app package of [TimeTracker](https://github.com/drytrix/TimeTracker) for the TOS 7 App Center.
Upstream project: https://github.com/drytrix/TimeTracker (GPL-3.0 license). Images: `drytrix/timetracker:5.24.0`, `postgres:16.16-alpine3.25`, `alpine:3.25.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon is the upstream TimeTracker icon (app/static/images/timetracker-logo-icon.svg), unchanged.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: TimeTracker, GPL-3.0 license, source code at https://github.com/drytrix/TimeTracker.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18113` | Web UI access (container port mapped to host port 18113) |
| File System: `DockerAppData/plainkit-timetracker/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-timetracker/`:

- `db -> /var/lib/postgresql/data (PostgreSQL database)`
- `data -> /data (uploaded files such as avatars and attachments, installation settings)`
- `logos -> /app/app/static/uploads (company logos)`
- `secrets -> /secrets (database password, session key and settings encryption key, generated on first start)`
- `login -> /login (password of the first administrator, generated on first start)`

No files are written outside the application data root.

## Screenshots

![01-login](screenshots/01-login.png)
![02-reports](screenshots/02-reports.png)
![03-log-time](screenshots/03-log-time.png)
![04-project](screenshots/04-project.png)
![05-create-user](screenshots/05-create-user.png)
