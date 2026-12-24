# Questly for TerraMaster TOS 7

Docker app package of [Questly](https://github.com/mahansford/questly) for the TOS 7 App Center.
Upstream project: https://github.com/mahansford/questly (AGPL-3.0 license). Images: `hansford909/questly:1.5.0`, `mongo:8.0.40-noble` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a reward chest with a star coin). It is not the Questly logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Questly, AGPL-3.0 license, source code at https://github.com/mahansford/questly.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18240` | Web UI access (container port mapped to host port 18240) |
| File System: `DockerAppData/plainkit-questly/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-questly/`:

- `db -> /data/db (MongoDB database: family, quests, rewards, points ledger)`
- `configdb -> /data/configdb (MongoDB configuration data)`
- `secrets -> /secrets (database password and cookie signing key, made on the first start)`
- `config -> /config (login.txt with the first grown-up login, timezone.txt)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Questly keeps in its MongoDB database (db/) the family's grown-ups with names, email addresses and password hashes (Werkzeug scrypt), the kids with names, avatars, colours and PIN hashes, quests, rewards, the points ledger, purchases, approvals and the notification feed (kept 90 days), and the notification channels with the tokens or addresses entered for them. secrets/ holds the database password and the cookie signing key, config/ the first grown-up login (login.txt) and the time zone. In this package the web fonts (fonts.googleapis.com) are taken out of the pages, the app then contacts no other host by itself. Notifications go only to the services a grown-up sets up (ntfy, Signal, Gotify, Telegram, Discord, Pushover or a webhook).
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-signin](screenshots/01-signin.png)
![02-who](screenshots/02-who.png)
![03-pin](screenshots/03-pin.png)
![04-kid-home](screenshots/04-kid-home.png)
![05-award](screenshots/05-award.png)
![06-shop](screenshots/06-shop.png)
![07-approvals](screenshots/07-approvals.png)
![08-rewards](screenshots/08-rewards.png)
![09-phone](screenshots/09-phone.png)
