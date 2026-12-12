# Nimbus for TerraMaster TOS 7

Docker app package of [Nimbus](https://github.com/Turbootzz/Nimbus) for the TOS 7 App Center.
Upstream project: https://github.com/Turbootzz/Nimbus (AGPL-3.0 license). Images: `turboot/nimbus:2.1.1`, `postgres:18.7-alpine3.25`, `busybox:1.37.0-musl` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (four dashboard tiles with status dots). It is not the Nimbus logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Nimbus, AGPL-3.0 license, source code at https://github.com/Turbootzz/Nimbus.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18147` | Web UI access (container port mapped to host port 18147) |
| File System: `DockerAppData/plainkit-nimbus/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-nimbus/`:

- `uploads -> /app/backend/uploads (uploaded icons, avatars and wallpapers, and in .secrets the keys that sign sessions and encrypt integration credentials)`
- `db -> /var/lib/postgresql (PostgreSQL database with users, dashboards, services, widgets and the check history)`
- `secrets -> /secrets (database password, generated on the first start)`
- `login -> /login (first password of admin@example.com, and the place for the reset-admin-password file)`

No files are written outside the application data root.

## Screenshots

![01-dashboard](screenshots/01-dashboard.png)
![02-metrics](screenshots/02-metrics.png)
![03-admin](screenshots/03-admin.png)
