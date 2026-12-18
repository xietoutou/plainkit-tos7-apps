# PriceBuddy for TerraMaster TOS 7

Docker app package of [PriceBuddy](https://github.com/jez500/pricebuddy) for the TOS 7 App Center.
Upstream project: https://github.com/jez500/pricebuddy (GPL-3.0 license). Images: `jez500/pricebuddy:v1.1.5`, `jez500/seleniumbase-scrapper:v1.0.1`, `mysql:8.4.13`, `busybox:1.37.0-musl` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a price tag with a falling line and a down arrow). It is not the PriceBuddy logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: PriceBuddy, GPL-3.0 license, source code at https://github.com/jez500/pricebuddy.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18179` | Web UI access (container port mapped to host port 18179) |
| File System: `DockerAppData/plainkit-pricebuddy/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-pricebuddy/`:

- `db -> /var/lib/mysql (MySQL database with accounts, products, stores, price history and settings)`
- `storage -> /app/storage (Laravel logs, cached views and files)`
- `secrets -> /secrets (database passwords and the application key, keep them with the database)`
- `login -> /login (admin-password.txt, the sign-in of the administrator)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
PriceBuddy keeps its data on the NAS: accounts, products, stores, price history and settings in MySQL (db), logs and cached views in storage, and in secrets the database passwords and the application key that encrypts the API keys and passwords saved in the settings. Every user sees only their own products. To read prices, the NAS requests the product pages that users add from those shops, for shops set to the browser scraper through the built-in Chrome container. Upstream's affiliate codes for Amazon and eBay links are turned off in this package. The web pages load the Inter font from fonts.bunny.net, and the account menu loads the avatar from ui-avatars.com, which receives the user's name for the initials. Data goes to other services only when an administrator sets them up: notifications (e-mail, Pushover, Gotify, Apprise, Telegram, Discord, ntfy), an AI provider, a SearXNG search, or currency conversion, which then downloads exchange rates from Frankfurter or Yahoo Finance once a day.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-sign-in](screenshots/01-sign-in.png)
![02-dashboard](screenshots/02-dashboard.png)
![03-products](screenshots/03-products.png)
![04-product](screenshots/04-product.png)
