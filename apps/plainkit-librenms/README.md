# LibreNMS for TerraMaster TOS 7

Docker app package of [LibreNMS](https://github.com/librenms/librenms) for the TOS 7 App Center.
Upstream project: https://github.com/librenms/librenms (GPL-3.0 license). Images: `librenms/librenms:26.11.0`, `mariadb:11.8.10-noble` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (network nodes above a pulse line). It is not the LibreNMS logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: LibreNMS, GPL-3.0 license, source code at https://github.com/librenms/librenms.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18157` | Web UI access (container port mapped to host port 18157) |
| File System: `DockerAppData/plainkit-librenms/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-librenms/`:

- `data -> /data (RRD graph files, logs, the application key and node id in .env, optional extra PHP settings in config)`
- `db -> /var/lib/mysql (MariaDB database with devices, ports, sensors, alerts, event log, users and settings)`
- `secrets -> /secrets (database passwords, generated on the first start)`
- `login -> /login (user name, e-mail and first password of the administrator, and the place for the reset-admin-password file)`

No files are written outside the application data root.

## Screenshots

![01-login](screenshots/01-login.png)
![02-eventlog](screenshots/02-eventlog.png)
![03-devices](screenshots/03-devices.png)
![04-device](screenshots/04-device.png)
![05-ports](screenshots/05-ports.png)
![06-settings](screenshots/06-settings.png)
