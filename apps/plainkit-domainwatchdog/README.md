# Domain Watchdog for TerraMaster TOS 7

Docker app package of [Domain Watchdog](https://github.com/maelgangloff/domain-watchdog) for the TOS 7 App Center.
Upstream project: https://github.com/maelgangloff/domain-watchdog (AGPL-3.0-or-later license). Images: `maelgangloff/domain-watchdog:v1.4.7`, `postgres:18.7-alpine3.25`, `valkey/valkey:9.0.9-alpine3.25`, `busybox:1.37.0-musl` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a globe under a magnifying glass with an alert dot). It is not the Domain Watchdog logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Domain Watchdog, AGPL-3.0-or-later license, source code at https://github.com/maelgangloff/domain-watchdog.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18162` | Web UI access (container port mapped to host port 18162) |
| File System: `DockerAppData/plainkit-domainwatchdog/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-domainwatchdog/`:

- `db -> /var/lib/postgresql (PostgreSQL database with the account, watchlists, domains and their history)`
- `valkey -> /data (queue of background jobs)`
- `web -> /app/var and worker -> /app/var (Symfony cache and logs of the web app and the worker)`
- `state -> /state (JWT key pair of the sessions, login marker)`
- `config -> /config (settings.env for the e-mail server)`
- `content -> /app/public/content (Markdown texts of the home, login, FAQ, terms and privacy pages)`
- `secrets -> /secrets (database password, APP_SECRET and JWT passphrase, generated on the first start)`
- `login -> /login (e-mail address and password of the account)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Domain Watchdog sends the domains you look up or watch to the public RDAP servers of the registries, downloads the TLD and registrar lists from IANA and ICANN once a month, and sends notifications only to the e-mail server and webhooks you set up. Registrar connectors contact the registrar only when you add one.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-login](screenshots/01-login.png)
![02-home](screenshots/02-home.png)
![03-domain](screenshots/03-domain.png)
![04-watchlists](screenshots/04-watchlists.png)
![05-tracking](screenshots/05-tracking.png)
![06-tld](screenshots/06-tld.png)
![07-new-watchlist](screenshots/07-new-watchlist.png)
