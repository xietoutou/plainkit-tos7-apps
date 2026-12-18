# Apache HertzBeat for TerraMaster TOS 7

Docker app package of [Apache HertzBeat](https://github.com/apache/hertzbeat) for the TOS 7 App Center.
Upstream project: https://github.com/apache/hertzbeat (Apache-2.0 license). Images: `apache/hertzbeat:1.9.1` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a monitor showing a heartbeat line). It is not the Apache HertzBeat logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Apache HertzBeat, Apache-2.0 license, source code at https://github.com/apache/hertzbeat.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18185` | Web UI access (container port mapped to host port 18185) |
| File System: `DockerAppData/plainkit-hertzbeat/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-hertzbeat/`:

- `data -> /hertzbeat/data (H2 database, metric history in history.duckdb, the sign-in key in .plainkit)`
- `logs -> /hertzbeat/logs (log files)`
- `ext-lib -> /hertzbeat/ext-lib (extra JDBC drivers, empty at first)`
- `login -> /login (admin-password.txt, the sign-in of the administrator)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Apache HertzBeat keeps its data on the NAS: monitors, settings, alerts and users in an H2 database and the metric history in a DuckDB file, both in data, the logs in logs. Upstream's web pages load a Matomo statistics script from analytics.apache.org, this package removes it, so the pages load nothing from other sites. The app contacts other hosts only for what you set up: the sites, devices and services you monitor, the notification channels you add (mail or SMS server, webhook, chat services), a Huawei Cloud OBS bucket if you pick it as file store in Settings, and an AI provider if you configure one.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-sign-in](screenshots/01-sign-in.png)
![02-monitors](screenshots/02-monitors.png)
![03-monitor-detail](screenshots/03-monitor-detail.png)
![04-dashboard](screenshots/04-dashboard.png)
