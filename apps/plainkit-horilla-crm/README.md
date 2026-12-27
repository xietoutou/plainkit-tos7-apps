# Horilla CRM for TerraMaster TOS 7

Docker app package of [Horilla CRM](https://github.com/horilla/horilla-crm) for the TOS 7 App Center.
Upstream project: https://github.com/horilla/horilla-crm (LGPL-2.1 license). Images: `alpine:3.25.0`, `postgres:16.16-alpine3.25`, `valkey/valkey:9.2.2-alpine3.25`, `horilla/horilla-crm:1.20.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a sales funnel over a contact card). It is not the Horilla logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Horilla CRM, LGPL-2.1 license, source code at https://github.com/horilla/horilla-crm.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18251` | Web UI access (container port mapped to host port 18251) |
| File System: `DockerAppData/plainkit-horilla-crm/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-horilla-crm/`:

- `db -> PostgreSQL data (all CRM records)`
- `media -> /app/media (uploaded files and pictures)`
- `redis -> Redis data (task queue)`
- `secrets -> database and Redis passwords, signing key`
- `login -> setup-password.txt (setup wizard and demo data loader)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Horilla CRM keeps its data in the PostgreSQL database in db/ (users with PBKDF2 password hashes, companies, leads, contacts, accounts, opportunities, activities, mail settings) and uploaded files in media/. Redis in redis/ holds the task queue and live notifications. secrets/ holds the random database and Redis passwords and the signing key (600), login/setup-password.txt the setup password (plain text). There is no telemetry. The browser loads company avatars from ui-avatars.com (the company name is sent) and the Inter font from fonts.gstatic.com. The server connects to the mail server you set up, to Google or Microsoft only if you connect those mail or calendar accounts, and to exchange rate services (api.frankfurter.dev and others) only if you turn on several currencies. In the test the containers made no outgoing connections while idle.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-dashboard](screenshots/01-dashboard.png)
![02-leads](screenshots/02-leads.png)
![03-opportunities](screenshots/03-opportunities.png)
![04-lead](screenshots/04-lead.png)
![05-accounts](screenshots/05-accounts.png)
![06-setup](screenshots/06-setup.png)
![07-phone](screenshots/07-phone.png)
