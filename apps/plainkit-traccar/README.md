# Traccar for TerraMaster TOS 7

Docker app package of [Traccar](https://github.com/traccar/traccar) for the TOS 7 App Center.
Upstream project: https://github.com/traccar/traccar (Apache-2.0 license). Images: `traccar/traccar:6.18.1-debian`, `postgres:18.7-alpine3.25`, `busybox:1.37.0-musl` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a map pin over a route). It is not the Traccar logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Traccar, Apache-2.0 license, source code at https://github.com/traccar/traccar.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18127` | Web UI access (container port mapped to host port 18127) |
| Network: Port `15055` | Positions from Traccar Client and OsmAnd, HTTP (container port 5055 mapped to host port 15055) |
| Network: Port `15023` | Positions from GT06 GPS trackers, TCP (container port 5023 mapped to host port 15023) |
| Network: Port `15027` | Positions from Teltonika GPS trackers, TCP (container port 5027 mapped to host port 15027) |
| Network: Port `15013` | Positions from H02 GPS trackers, TCP (container port 5013 mapped to host port 15013) |
| Network: Port `15093` | Positions from GPS watches using the Watch protocol, TCP (container port 5093 mapped to host port 15093) |
| File System: `DockerAppData/plainkit-traccar/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-traccar/`:

- `data -> /opt/traccar/data (media files such as photos sent by trackers, web interface overrides, and the marker of the first start)`
- `db -> /var/lib/postgresql (PostgreSQL database with devices, positions, users, geofences and settings)`
- `secrets -> /secrets (database password and the first administrator password, generated on first start, owner-only)`
- `login -> /login (first password of admin, and the place for the reset-admin-password file)`

No files are written outside the application data root.

## Screenshots

![01-live-map](screenshots/01-live-map.png)
![02-route-replay](screenshots/02-route-replay.png)
![03-speed-chart](screenshots/03-speed-chart.png)
![04-users](screenshots/04-users.png)
