# Silo for TerraMaster TOS 7

Docker app package of [Silo](https://github.com/pgsty/silo) for the TOS 7 App Center.
Upstream project: https://github.com/pgsty/silo (AGPL-3.0 license). Images: `pgsty/silo:RELEASE.2026-12-07T07-00-00Z` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon is the upstream Silo emblem (silo.svg from its web console), used unchanged.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Silo, AGPL-3.0 license, source code at https://github.com/pgsty/silo.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `19001` | Web UI access (container port mapped to host port 19001) |
| Network: Port `19000` | S3 API endpoint for backup tools and other S3 clients (container port 9000 mapped to host port 19000) |
| File System: `DockerAppData/plainkit-silo/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-silo/`:

- `data -> /data (buckets and objects, stored in Silo's own on-disk format)`
- `login -> /login (admin-password.txt: the password of the admin account, created on first start)`

No files are written outside the application data root.

## Screenshots

![01-login](screenshots/01-login.png)
![02-overview](screenshots/02-overview.png)
![03-create-bucket](screenshots/03-create-bucket.png)
![04-bucket](screenshots/04-bucket.png)
