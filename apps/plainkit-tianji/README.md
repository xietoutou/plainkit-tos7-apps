# Tianji for TerraMaster TOS 7

Docker app package of [Tianji](https://github.com/msgbyte/tianji) for the TOS 7 App Center.
Upstream project: https://github.com/msgbyte/tianji (Apache-2.0 license). Images: `moonrailgun/tianji:2.2.5`, `postgres:17.12-alpine3.25`, `alpine:3.25.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a monitor screen with bars, a pulse line and a status dot). It is not the Tianji logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Tianji, Apache-2.0 license, source code at https://github.com/msgbyte/tianji.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18170` | Web UI access (container port mapped to host port 18170) |
| File System: `DockerAppData/plainkit-tianji/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-tianji/`:

- `db -> /var/lib/postgresql/data (PostgreSQL database with websites, visits, monitors and their results, server reports, users, workspaces and API keys)`
- `login -> /login (admin-password.txt, the first password of the admin account)`
- `config -> /config (registration.txt, on or off for sign-up)`
- `secrets -> /secrets (database password and the secret that signs sign-in tokens, generated on first start)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Tianji keeps its PostgreSQL database on the NAS: websites and their visits (pages, referrers, browser, system, device, screen size, language, the visitor IP address and the country, region and city looked up in the built-in location database), monitors and their results, server reports, surveys, feeds, short links, users, workspaces and API keys. Anonymous usage telemetry is turned off and nothing is sent to the Tianji project. Monitors and notification channels contact only the addresses and services you add. The API documentation page (/open/_ui) loads its viewer from unpkg.com and the Tianji logo from tianji.dev when you open it. AI features stay off because no AI key is set.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-sign-in](screenshots/01-sign-in.png)
![02-website](screenshots/02-website.png)
![03-monitor](screenshots/03-monitor.png)
![04-servers](screenshots/04-servers.png)
