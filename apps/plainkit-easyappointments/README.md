# Easy!Appointments for TerraMaster TOS 7

Docker app package of [Easy!Appointments](https://github.com/alextselegidis/easyappointments) for the TOS 7 App Center.
Upstream project: https://github.com/alextselegidis/easyappointments (GPL-3.0 license). Images: `alextselegidis/easyappointments:1.5.2`, `mariadb:11.8.10-noble`, `busybox:1.37.0-musl` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a calendar with a clock). It is not the Easy!Appointments logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Easy!Appointments, GPL-3.0 license, source code at https://github.com/alextselegidis/easyappointments.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18139` | Web UI access (container port mapped to host port 18139) |
| File System: `DockerAppData/plainkit-easyappointments/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-easyappointments/`:

- `db -> /var/lib/mysql (MariaDB database with appointments, customers, services, users and settings)`
- `storage -> /var/www/html/storage (sessions, uploads, logs and backups)`
- `config -> /config (email.php, the mail settings, created on the first start and edited by the user)`
- `secrets -> /secrets (database passwords, generated on the first start, owner-only)`
- `login -> /login (first password of admin, and the place for the reset-admin-password file)`

No files are written outside the application data root.

## Screenshots

![01-booking](screenshots/01-booking.png)
![02-confirm](screenshots/02-confirm.png)
![03-calendar](screenshots/03-calendar.png)
