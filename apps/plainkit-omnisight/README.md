# OmniSight for TerraMaster TOS 7

Docker app package of [OmniSight](https://github.com/caglaryalcin/OmniSight) for the TOS 7 App Center.
Upstream project: https://github.com/caglaryalcin/OmniSight (GPL-2.0 license). Images: `caglaryalcin/omnisight:v2.7.10` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a monitor with a pulse line under a watching eye). It is not the OmniSight logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: OmniSight, GPL-2.0 license, source code at https://github.com/caglaryalcin/OmniSight.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18229` | Web UI access (container port mapped to host port 18229) |
| File System: `DockerAppData/plainkit-omnisight/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-omnisight/`:

- `data -> /app/data (settings, accounts, sessions, logs, metric history, encryption key, uploaded icons)`
- `login -> /login (login.txt with the first administrator's user name and password)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
OmniSight keeps its settings (with the saved passwords of the watched systems encrypted with data/secret.key), the user accounts (salted scrypt password hashes), sessions, the audit and event logs and the metric history as files in data/. login/ holds the first administrator's user name and password. OmniSight connects only to the systems and alert services you set up (and receives data from the agents you install). The public IP lookup (api.ipify.org) and the update check (GitHub) are switched off, and the pages load nothing from other hosts (no Google Fonts, no icon CDN).
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-dashboard](screenshots/01-dashboard.png)
![02-linux-server](screenshots/02-linux-server.png)
![03-service-checks](screenshots/03-service-checks.png)
![04-agents](screenshots/04-agents.png)
![05-event-center](screenshots/05-event-center.png)
![06-settings-checks](screenshots/06-settings-checks.png)
![07-users](screenshots/07-users.png)
