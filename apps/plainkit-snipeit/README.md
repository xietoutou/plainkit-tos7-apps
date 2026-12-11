# Snipe-IT for TerraMaster TOS 7

Docker app package of [Snipe-IT](https://github.com/grokability/snipe-it) for the TOS 7 App Center.
Upstream project: https://github.com/grokability/snipe-it (AGPL-3.0 license). Images: `snipe/snipe-it:v8.8.6-alpine`, `mariadb:11.8.10-noble`, `alpine:3.25.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon is the upstream Snipe-IT mascot (public/img/snipe-logo-bug.png; upstream ships no vector logo), traced into a plain vector SVG with the same colours.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Snipe-IT, AGPL-3.0 license, source code at https://github.com/grokability/snipe-it.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18086` | Web UI access (container port mapped to host port 18086) |
| File System: `DockerAppData/plainkit-snipeit/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-snipeit/`:

- `data -> /var/lib/snipeit (uploaded images and files, barcodes, the app key and the API signing keys)`
- `storage -> /var/www/html/storage (backups in app/backups, logs, sessions and cache)`
- `db -> /var/lib/mysql (MariaDB database with assets, users, history and settings)`
- `secrets -> /secrets (random database passwords, created on first start, owner-only)`

No files are written outside the application data root.

## Screenshots

![01-preflight](screenshots/01-preflight.png)
![02-admin-user](screenshots/02-admin-user.png)
![03-dashboard](screenshots/03-dashboard.png)
![05-assets](screenshots/05-assets.png)
![06-asset-detail](screenshots/06-asset-detail.png)
![07-backups](screenshots/07-backups.png)
![08-after-reinstall](screenshots/08-after-reinstall.png)
