# ThingsBoard for TerraMaster TOS 7

Docker app package of [ThingsBoard](https://github.com/thingsboard/thingsboard) for the TOS 7 App Center.
Upstream project: https://github.com/thingsboard/thingsboard (Apache-2.0 license). Images: `thingsboard/tb-node:4.3.1.9`, `postgres:16.16-alpine3.25`, `alpine:3.25.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a gauge with a wireless sensor dot). It is not the ThingsBoard logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: ThingsBoard, Apache-2.0 license, source code at https://github.com/thingsboard/thingsboard.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18119` | Web UI access (container port mapped to host port 18119) |
| File System: `DockerAppData/plainkit-thingsboard/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-thingsboard/`:

- `db -> /var/lib/postgresql/data (PostgreSQL database: tenants, users, devices, telemetry, dashboards, rule chains)`
- `secrets -> /secrets (database password, JWT signing key and first-start markers, generated on first start)`
- `login -> /login (first password of the system administrator sysadmin@thingsboard.org, generated on first start)`

No files are written outside the application data root.

## Screenshots

![01-dashboard](screenshots/01-dashboard.png)
![02-telemetry](screenshots/02-telemetry.png)
![03-mqtt-connectivity](screenshots/03-mqtt-connectivity.png)
![04-tenant-home](screenshots/04-tenant-home.png)
![05-customer-view](screenshots/05-customer-view.png)
![06-sysadmin-tenants](screenshots/06-sysadmin-tenants.png)
