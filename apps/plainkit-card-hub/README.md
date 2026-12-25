# Card-Hub for TerraMaster TOS 7

Docker app package of [Card-Hub](https://github.com/aon082910/card-hub) for the TOS 7 App Center.
Upstream project: https://github.com/aon082910/card-hub (MIT license). Images: `allornothing/card-hub:3.2.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a graded card in its case). It is not the Card-Hub logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Card-Hub, MIT license, source code at https://github.com/aon082910/card-hub.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18248` | Web UI access (container port mapped to host port 18248) |
| File System: `DockerAppData/plainkit-card-hub/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-card-hub/`:

- `data -> /data (cardhub.db, images/, backups/, totp.key)`
- `config -> /config (login.txt with the first account)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Card-Hub keeps in data/: cardhub.db (SQLite: accounts with argon2id password hashes, sessions, sealed authenticator secrets, your cards with prices, notes and storage places, grading, sales, trades, share links, messages between accounts, settings including any API keys you add, and an audit log), images/ (card pictures you upload), backups/ (automatic database copies) and totp.key (the key that seals the authenticator secrets). config/login.txt holds the first password in plain text (600). There is no telemetry. The server connects out only when you use a feature: card look-ups go to api.tcgdex.net, api.scryfall.com and db.ygoprodeck.com, and only with your own keys to PokéWallet, eBay, TCGplayer, Card Kingdom, Datalab (OCR) or a webhook you set. In the browser, look-up results show card pictures from those services and the camera scanner loads its OCR engine from cdn.jsdelivr.net. In the test the container made no outgoing connections until a look-up was made.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-dashboard](screenshots/01-dashboard.png)
![02-collection](screenshots/02-collection.png)
![03-card](screenshots/03-card.png)
![04-grading](screenshots/04-grading.png)
![05-share-link](screenshots/05-share-link.png)
![06-users](screenshots/06-users.png)
![07-phone](screenshots/07-phone.png)
