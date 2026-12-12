# Matomo for TerraMaster TOS 7

Docker app package of [Matomo](https://github.com/matomo-org/matomo) for the TOS 7 App Center.
Upstream project: https://github.com/matomo-org/matomo (GPL-3.0-or-later license). Images: `matomo:6.0.0-fpm-alpine`, `mariadb:11.8.10-noble`, `nginxinc/nginx-unprivileged:1.31.7-alpine3.24`, `busybox:1.37.0-musl` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a bar chart with a trend line). It is not the Matomo logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Matomo, GPL-3.0-or-later license, source code at https://github.com/matomo-org/matomo.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18128` | Web UI access (container port mapped to host port 18128) |
| File System: `DockerAppData/plainkit-matomo/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-matomo/`:

- `html -> /var/www/html (the Matomo program, copied from the image when the version changes, with config/config.ini.php, installed plugins and the tmp folder)`
- `state -> /state (markers of the installed version and of the first setup)`
- `db -> /var/lib/mysql (MariaDB database with websites, visits, reports, users and settings)`
- `secrets -> /secrets (database passwords and the first super user password, generated on first start, owner-only)`
- `login -> /login (first password of admin, and the place for the reset-admin-password file)`

No files are written outside the application data root.

## Screenshots

![01-visitors-overview](screenshots/01-visitors-overview.png)
![02-channels](screenshots/02-channels.png)
![03-pages](screenshots/03-pages.png)
![04-devices](screenshots/04-devices.png)
