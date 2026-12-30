# solidtime for TerraMaster TOS 7

Docker app package of [solidtime](https://github.com/solidtime-io/solidtime) for the TOS 7 App Center.
Upstream project: https://github.com/solidtime-io/solidtime (AGPL-3.0-or-later license). Images: `solidtime/solidtime:0.24.0`, `postgres:18.7-alpine3.25`, `busybox:1.37.0-musl` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a stopwatch over a timesheet bar). It is not the solidtime logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: solidtime, AGPL-3.0-or-later license, source code at https://github.com/solidtime-io/solidtime.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18129` | Web UI access (container port mapped to host port 18129) |
| File System: `DockerAppData/plainkit-solidtime/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-solidtime/`:

- `storage -> /var/www/html/storage (uploaded files, exports, the keys that sign API tokens, and caches)`
- `storage/app/public -> /var/www/html/public/storage (the same public files, served read-only by the web server)`
- `db -> /var/lib/postgresql (PostgreSQL database with organizations, users, clients, projects, time entries and reports)`
- `secrets -> /secrets (database password, application key and the first account password, generated on first start, owner-only)`
- `login -> /login (first password of admin@solidtime.local, and the place for the reset-admin-password file)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-dashboard](screenshots/01-dashboard.png)
![02-time](screenshots/02-time.png)
![03-calendar](screenshots/03-calendar.png)
![04-reporting](screenshots/04-reporting.png)
