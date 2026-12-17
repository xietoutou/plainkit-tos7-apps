# Reitti for TerraMaster TOS 7

Docker app package of [Reitti](https://github.com/dedicatedcode/reitti) for the TOS 7 App Center.
Upstream project: https://github.com/dedicatedcode/reitti (AGPL-3.0 license). Images: `dedicatedcode/reitti:5.13.4`, `dedicatedcode/reitti-tile-cache:5.13.4`, `imresamu/postgis:17-3.5.4-alpine3.23`, `redis:8.12.2`, `alpine:3.25.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon is the upstream Reitti logo (src/main/resources/static/img/logo.svg, editor metadata removed) placed on a dark rounded square like upstream's PNG icons.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Reitti, AGPL-3.0 license, source code at https://github.com/dedicatedcode/reitti.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18103` | Web UI access (container port mapped to host port 18103) |
| File System: `DockerAppData/plainkit-reitti/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-reitti/`:

- `db -> /var/lib/postgresql/data (PostGIS database with accounts, devices, all location points, visits and trips)`
- `data -> /data (uploaded files such as avatars)`
- `redis -> /data in the Redis container (cache, can be deleted)`
- `tiles -> /var/cache/nginx (map tile cache, up to about 3 GB, can be deleted)`
- `secrets -> /secrets (database password, generated on first start)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-setup](screenshots/01-setup.png)
![02-import](screenshots/02-import.png)
![03-timeline](screenshots/03-timeline.png)
![04-api-token](screenshots/04-api-token.png)
![05-after-reinstall](screenshots/05-after-reinstall.png)
