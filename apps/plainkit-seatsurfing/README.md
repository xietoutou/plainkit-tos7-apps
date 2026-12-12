# Seatsurfing for TerraMaster TOS 7

Docker app package of [Seatsurfing](https://github.com/seatsurfing/seatsurfing) for the TOS 7 App Center.
Upstream project: https://github.com/seatsurfing/seatsurfing (GPL-3.0 license). Images: `seatsurfing/backend:1.147.2`, `postgres:18.7-alpine3.25`, `busybox:1.37.0-musl` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a desk with a location pin). It is not the Seatsurfing logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Seatsurfing, GPL-3.0 license, source code at https://github.com/seatsurfing/seatsurfing.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18125` | Web UI access (container port mapped to host port 18125) |
| File System: `DockerAppData/plainkit-seatsurfing/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-seatsurfing/`:

- `db -> /var/lib/postgresql (PostgreSQL database: organization, users, areas with floor plans, spaces, bookings and settings)`
- `secrets -> /secrets (database password, encryption key and the first administrator password, generated on first start, owner-only)`
- `login -> /login (first password of admin@seatsurfing.local, and the place for the reset-admin-password file)`
- `launcher -> /launcher (a copy of BusyBox from the busybox image, used to start the server)`

No files are written outside the application data root.

## Screenshots

![01-book-a-space](screenshots/01-book-a-space.png)
![02-admin-dashboard](screenshots/02-admin-dashboard.png)
![03-my-bookings](screenshots/03-my-bookings.png)
![04-users](screenshots/04-users.png)
