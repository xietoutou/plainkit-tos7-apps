# phpIPAM for TerraMaster TOS 7

Docker app package of [phpIPAM](https://github.com/phpipam/phpipam) for the TOS 7 App Center.
Upstream project: https://github.com/phpipam/phpipam (GPL-3.0-only license). Images: `phpipam/phpipam-www:v1.9.3`, `mariadb:11.8.10-noble`, `alpine:3.25.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a small network tree). It is not the phpIPAM logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: phpIPAM, GPL-3.0-only license, source code at https://github.com/phpipam/phpipam.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18124` | Web UI access (container port mapped to host port 18124) |
| File System: `DockerAppData/plainkit-phpipam/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-phpipam/`:

- `db -> /var/lib/mysql (MariaDB database: sections, subnets, addresses, VLANs, devices, users and settings)`
- `logo -> /phpipam/public/css/images/logo (custom logo uploaded in Administration > phpIPAM settings)`
- `secrets -> /secrets (database passwords and the first administrator password, generated on first start, owner-only)`
- `login -> /login (first password of the administrator Admin, and the place for the reset-admin-password file)`

No files are written outside the application data root.

## Screenshots

![01-subnet](screenshots/01-subnet.png)
![02-dashboard](screenshots/02-dashboard.png)
![03-section](screenshots/03-section.png)
![04-ipcalc](screenshots/04-ipcalc.png)
