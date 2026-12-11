# titra for TerraMaster TOS 7

Docker app package of [titra](https://github.com/titraio/titra) for the TOS 7 App Center.
Upstream project: https://github.com/titraio/titra (AGPL-3.0 license). Images: `titraio/titra:v1.2.1`, `mongo:8.0.40-noble`, `alpine:3.25.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon is the upstream titra logo (public/img/navbar_logo.svg), unchanged and centred on a white rounded square.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: titra, AGPL-3.0 license, source code at https://github.com/titraio/titra.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18097` | Web UI access (container port mapped to host port 18097) |
| File System: `DockerAppData/plainkit-titra/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-titra/`:

- `db -> /data/db (MongoDB database with accounts, projects and time entries)`
- `configdb -> /data/configdb (MongoDB config directory, normally empty)`
- `secrets -> /secrets (mongo_password, generated on first start; read-only for MongoDB and titra)`

No files are written outside the application data root.

## Screenshots

![01-sign-in](screenshots/01-sign-in.png)
![02-details](screenshots/02-details.png)
![03-overview](screenshots/03-overview.png)
![04-admin-users](screenshots/04-admin-users.png)
![05-sign-in-no-register](screenshots/05-sign-in-no-register.png)
![06-member-details](screenshots/06-member-details.png)
![07-track-time](screenshots/07-track-time.png)
![08-after-reinstall](screenshots/08-after-reinstall.png)
