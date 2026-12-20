# Alerta for TerraMaster TOS 7

Docker app package of [Alerta](https://github.com/alerta/alerta) for the TOS 7 App Center.
Upstream project: https://github.com/alerta/alerta (Apache-2.0 license). Images: `alerta/alerta-web:9.2.0`, `postgres:18.7-alpine3.25`, `alpine:3.25.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a bell with three severity bars). It is not the Alerta logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: alerta, Apache-2.0 license, source code at https://github.com/alerta/alerta.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18212` | Web UI access (container port mapped to host port 18212) |
| File System: `DockerAppData/plainkit-alerta/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-alerta/`:

- `db -> /var/lib/postgresql (PostgreSQL database with alerts, heartbeats, blackouts, users, groups, permissions and API keys)`
- `data -> /data (session signing key secret_key and the marker of the last applied login file)`
- `secrets -> /secrets (database password, generated on first start, owner-only)`
- `login -> /login (admin-password.txt with the administrator user name and password)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Alerta keeps its data in the PostgreSQL database in db/: alerts with their attributes, notes and history (including the IP address of the sender, added by the remote_ip plugin), heartbeats, blackouts, users (login, name, optional e-mail, bcrypt password hashes, last sign-in), groups, permissions and API keys. data/ holds the session signing key, secrets/ the database password, login/ the administrator user name and password. The container log lists errors only, no requests. Alerta makes no outbound connections: this package does not set up the notification plugins (chat, e-mail, paging), and the pages load nothing from other hosts (checked).
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-alerts](screenshots/01-alerts.png)
![02-alert](screenshots/02-alert.png)
![03-heartbeats](screenshots/03-heartbeats.png)
![04-users](screenshots/04-users.png)
![05-blackouts](screenshots/05-blackouts.png)
![06-signin](screenshots/06-signin.png)
