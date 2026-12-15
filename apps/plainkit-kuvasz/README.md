# Kuvasz for TerraMaster TOS 7

Docker app package of [Kuvasz](https://github.com/kuvasz-uptime/kuvasz) for the TOS 7 App Center.
Upstream project: https://github.com/kuvasz-uptime/kuvasz (AGPL-3.0 license). Images: `kuvaszmonitoring/kuvasz:4.10.0`, `postgres:18.7-alpine3.25`, `busybox:1.37.0-musl` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a row of uptime bars with one outage, and a padlock for SSL). It is not the Kuvasz logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Kuvasz, AGPL-3.0 license, source code at https://github.com/kuvasz-uptime/kuvasz.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18158` | Web UI access (container port mapped to host port 18158) |
| File System: `DockerAppData/plainkit-kuvasz/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-kuvasz/`:

- `db -> /var/lib/postgresql (PostgreSQL database with monitors, check history, incidents, status pages and maintenance windows)`
- `config -> /config (kuvasz.yml for notifications and other settings, timezone with the time zone name)`
- `secrets -> /secrets (database password and session key base, generated on the first start)`
- `login -> /login (user name and password of the administrator, optional REST API key)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Kuvasz contacts the hosts and URLs you add as monitors, and the notification services you configure in config/kuvasz.yml. Its update check against GitHub is turned off.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-login](screenshots/01-login.png)
![02-dashboard](screenshots/02-dashboard.png)
![03-http-monitors](screenshots/03-http-monitors.png)
![04-monitor](screenshots/04-monitor.png)
![05-ping-monitors](screenshots/05-ping-monitors.png)
![06-incidents](screenshots/06-incidents.png)
![07-integrations](screenshots/07-integrations.png)
![08-settings](screenshots/08-settings.png)
