# LibreBooking for TerraMaster TOS 7

Docker app package of [LibreBooking](https://github.com/LibreBooking/librebooking) for the TOS 7 App Center.
Upstream project: https://github.com/LibreBooking/librebooking (GPL-3.0 license). Images: `librebooking/librebooking:8.0.0-3.7.0`, `mariadb:11.8.10-noble` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon is the upstream LibreBooking favicon (Web/favicon.svg), unchanged.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: LibreBooking, GPL-3.0 license, source code at https://github.com/LibreBooking/librebooking.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18114` | Web UI access (container port mapped to host port 18114) |
| File System: `DockerAppData/plainkit-librebooking/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-librebooking/`:

- `db -> /var/lib/mysql (MariaDB database)`
- `config -> /var/www/html/config (settings file config.php, created on first start and then edited in Application Configuration)`
- `uploads -> /var/www/html/Web/uploads (resource images, reservation attachments, terms of service files)`
- `secrets -> /secrets (database passwords, generated on first start)`
- `login -> /login (password of the first administrator, generated on first start)`

No files are written outside the application data root.

## Screenshots

![01-login](screenshots/01-login.png)
![02-schedule](screenshots/02-schedule.png)
![03-reservation](screenshots/03-reservation.png)
![04-resources](screenshots/04-resources.png)
![05-users](screenshots/05-users.png)
