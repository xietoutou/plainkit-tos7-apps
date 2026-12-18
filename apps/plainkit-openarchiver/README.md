# Open Archiver for TerraMaster TOS 7

Docker app package of [Open Archiver](https://github.com/LogicLabs-OU/OpenArchiver) for the TOS 7 App Center.
Upstream project: https://github.com/LogicLabs-OU/OpenArchiver (AGPL-3.0 license). Images: `logiclabshq/open-archiver:v0.7.0`, `postgres:17.12-alpine3.25`, `valkey/valkey:9.2.2-alpine3.25`, `getmeili/meilisearch:v1.38.2`, `nginxinc/nginx-unprivileged:1.31.7-alpine3.24`, `alpine:3.25.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (an envelope in an archive box with a magnifier). It is not the Open Archiver logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Open Archiver, AGPL-3.0 license, source code at https://github.com/LogicLabs-OU/OpenArchiver.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18169` | Web UI access (container port mapped to host port 18169) |
| File System: `DockerAppData/plainkit-openarchiver/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-openarchiver/`:

- `data -> /var/data/open-archiver (archived emails as .eml files and their attachments)`
- `db -> /var/lib/postgresql/data (PostgreSQL database with sources, users, roles, API keys, audit and integrity data)`
- `meili -> /meili_data (full-text search index)`
- `redis -> /data (Valkey job queues)`
- `login -> /login (admin-password.txt, the first password of the admin account)`
- `secrets -> /secrets (database and Valkey passwords, Meilisearch key, JWT secret and the key that encrypts stored mailbox credentials, generated on first start)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Open Archiver keeps the archived emails (.eml files with attachments), its PostgreSQL database (sources, users, roles, API keys, audit and integrity data, encrypted mailbox credentials), the job queues and the search index on the NAS. It has no telemetry and Meilisearch analytics are turned off. It connects to the mail servers and accounts you add as sources (IMAP, JMAP, Google Workspace, Microsoft 365) to read their mail. The web interface asks api.github.com for the latest Open Archiver release, at most once an hour while pages are opened, which shows your NAS IP address to GitHub. Single sign-on (SAML/OIDC) is used only after you set it up.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-sign-in](screenshots/01-sign-in.png)
![02-dashboard](screenshots/02-dashboard.png)
![03-archived-emails](screenshots/03-archived-emails.png)
![04-email](screenshots/04-email.png)
![05-search](screenshots/05-search.png)
