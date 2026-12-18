# DomainMOD for TerraMaster TOS 7

Docker app package of [DomainMOD](https://github.com/domainmod/domainmod) for the TOS 7 App Center.
Upstream project: https://github.com/domainmod/domainmod (GPL-3.0 license). Images: `domainmod/domainmod:5.01.0`, `mariadb:11.8.10-noble`, `busybox:1.37.0-musl` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a globe with a calendar and a check mark). It is not the DomainMOD logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: DomainMOD, GPL-3.0 license, source code at https://github.com/domainmod/domainmod.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18181` | Web UI access (container port mapped to host port 18181) |
| File System: `DockerAppData/plainkit-domainmod/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-domainmod/`:

- `db -> /var/lib/mysql (MariaDB database with domains, assets, costs, users and settings)`
- `app -> /var/www/html (DomainMOD program files copied from the image, config.inc.php and the temp working folder)`
- `secrets -> /secrets (database passwords and DomainMOD's secret key, keep them with the database)`
- `login -> /login (admin-password.txt, the sign-in of the administrator)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
DomainMOD keeps its data on the NAS: domains, registrars, accounts, hosting, SSL certificates, costs, users and settings in MariaDB (db), the program files and DomainMOD's working folder in app, and in secrets the database passwords and the key that encrypts saved registrar and provider logins and MFA secrets. The web pages load nothing from other sites. The scheduled tasks make some requests on their own: once a day a check for a new version (raw.githubusercontent.com, can be turned off in Administration, Task Scheduler), and when domains are refreshed, registration data from the registries' RDAP and WHOIS servers, found through data.iana.org and www.iana.org. Other requests are made only for what users set up: registrar and SSL provider APIs, watch list and redirect checks of their own websites, exchange rates from the currency API on cdn.jsdelivr.net when costs use other currencies, e-mail through the configured SMTP server, chat notifications (Slack, Microsoft Teams, Discord, Telegram), single sign-on, the Data Warehouse (WHM and cPanel servers) and For Sale publishing. The administration page that shows the public IP address of the NAS asks api.ipify.org.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-sign-in](screenshots/01-sign-in.png)
![02-dashboard](screenshots/02-dashboard.png)
![03-domains](screenshots/03-domains.png)
![04-renew-or-drop](screenshots/04-renew-or-drop.png)
