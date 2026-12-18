# DefectDojo for TerraMaster TOS 7

Docker app package of [DefectDojo](https://github.com/DefectDojo/django-DefectDojo) for the TOS 7 App Center.
Upstream project: https://github.com/DefectDojo/django-DefectDojo (BSD-3-Clause license). Images: `defectdojo/defectdojo-django:3.6.100`, `defectdojo/defectdojo-nginx:3.6.100`, `postgres:18.6-alpine`, `valkey/valkey:9.1.2-alpine`, `alpine:3.25.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a shield with severity bars and a check mark). It is not the DefectDojo logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: DefectDojo, BSD-3-Clause license, source code at https://github.com/DefectDojo/django-DefectDojo.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18177` | Web UI access (container port mapped to host port 18177) |
| File System: `DockerAppData/plainkit-defectdojo/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-defectdojo/`:

- `secrets -> /secrets (secret-key, aes-key for stored credentials, db-password and db-url, created on the first start)`
- `postgres -> /var/lib/postgresql/data (the PostgreSQL database with all products, findings, users and settings)`
- `valkey -> /data (Valkey snapshot of the background job queue and cache)`
- `media -> /app/media (uploaded files and images attached to findings)`
- `login -> /login (admin-password.txt, the sign-in of the administrator)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
DefectDojo keeps everything on the NAS: products, engagements, tests, findings, users and settings in PostgreSQL (postgres folder), uploaded files and images in media, the job queue and cache in Valkey (valkey folder), and the random keys and database password in secrets. Uploaded files are served only to signed-in users who may see the finding they belong to. Nothing is sent out by default: the product announcement banner that would load from the DefectDojo cloud is turned off, password reset e-mails are off and no mail server is set. Data goes out only if an administrator sets it up: Jira or GitHub integration, notifications to Slack, Microsoft Teams, e-mail or webhooks, or tool configurations that pull results from other services. The Upgrade to Pro link in the menu only opens the vendor web site when clicked.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-sign-in](screenshots/01-sign-in.png)
![02-dashboard](screenshots/02-dashboard.png)
![03-findings](screenshots/03-findings.png)
![04-finding](screenshots/04-finding.png)
