# SolidPing for TerraMaster TOS 7

Docker app package of [SolidPing](https://github.com/fclairamb/solidping) for the TOS 7 App Center.
Upstream project: https://github.com/fclairamb/solidping (AGPL-3.0 license). Images: `fclairamb/solidping:0.71.0`, `python:3.15.3-alpine3.25` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a monitor with a pulse line and a check mark). It is not the SolidPing logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: SolidPing, AGPL-3.0 license, source code at https://github.com/fclairamb/solidping.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18194` | Web UI access (container port mapped to host port 18194) |
| File System: `DockerAppData/plainkit-solidping/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-solidping/`:

- `data -> /data (SQLite database, uploaded files, encryption.key and .plainkit with the checksum of the applied login file)`
- `conf -> /conf (config.local.yml with the email and password of the login file, written at every start, owner-only)`
- `login -> /login (admin-password.txt, email and password of the first super admin)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
SolidPing keeps checks, results, incidents, status pages, users and settings in a SQLite database in data, together with uploaded files (logos, status page assets) and encryption.key, the key that encrypts the credentials stored for checks and notifications. conf holds config.local.yml, written from the login file at every start, login the email and password of the first super admin. SolidPing connects to the hosts and services you set up checks for and sends notifications to the channels you configure (mail server, webhooks, chat and push services). Every 5 minutes it reads the manifest of its own version of the SolidPing image from ghcr.io, anonymously (its built-in registry serves that image to private agents, the image layers are downloaded only once private agents are used). In this package the anonymous daily usage report to the SolidPing project is off, the one-time How did you hear about SolidPing prompt (its answers go to contact.solidping.io) is off, a new install has no sample checks (upstream adds checks of public websites), and product analytics stay off as upstream ships them (no PostHog key). The pages load nothing from other sites. Only when you use them: the Star on GitHub link opens github.com, documentation links open solidping.io, and the AI assistant stays off until you enter the key of an AI provider.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-sign-in](screenshots/01-sign-in.png)
![02-new-password](screenshots/02-new-password.png)
![03-dashboard](screenshots/03-dashboard.png)
![04-checks](screenshots/04-checks.png)
![05-check](screenshots/05-check.png)
![06-incidents](screenshots/06-incidents.png)
