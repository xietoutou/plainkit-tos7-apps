# TradeTally for TerraMaster TOS 7

Docker app package of [TradeTally](https://github.com/GeneBO98/tradetally) for the TOS 7 App Center.
Upstream project: https://github.com/GeneBO98/tradetally (Apache-2.0 license). Images: `potentialmidas/tradetally:2.19.0`, `postgres:18.6-alpine`, `busybox:1.37.0-musl` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a notebook with three candlesticks). It is not the TradeTally logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: TradeTally, Apache-2.0 license, source code at https://github.com/GeneBO98/tradetally.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18180` | Web UI access (container port mapped to host port 18180) |
| File System: `DockerAppData/plainkit-tradetally/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-tradetally/`:

- `db -> /var/lib/postgresql/data (PostgreSQL database with accounts, trades, journal and settings)`
- `uploads -> /app/backend/uploads (chart images, journal images and avatars)`
- `backups -> /backups (backups made in the admin area)`
- `secrets -> /secrets (database password, sign-in token key and broker credential key, keep them with the database)`
- `login -> /login (admin-password.txt, the sign-in of the administrator)`
- `config -> /config (settings.env: address, sign-up mode, market data keys, e-mail)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
TradeTally keeps its data on the NAS: accounts, trades, journal entries, settings and broker connections in PostgreSQL (db), uploaded files such as chart images and avatars in uploads, backups made in the admin area in backups, and in secrets the database password, the key that signs sign-in tokens and the key that encrypts saved broker credentials. Anonymous error reporting and the PostHog analytics are off. Without any setup, the NAS downloads public news feeds every hour for Web Mentions (SEC, Federal Reserve, IMF, World Bank, Yahoo Finance and MarketWatch), which can be turned off in config/settings.env, and when a trade chart cannot be served by a configured market data provider, upstream loads the prices of that symbol from Yahoo Finance. The browser loads company logos for the symbols of your trades from assets.parqet.com and images.financialmodelingprep.com, which receive the ticker symbols, and the sign-in page shows a badge image from betterlaunch.co. Data goes to other services only when they are set up: market data providers (Finnhub, FMP, Alpha Vantage, Databento) receive symbols, an AI provider receives the trades and notes it analyses, e-mail goes through the SMTP server you set, and broker or app connections a user sets up exchange data with those services.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-sign-in](screenshots/01-sign-in.png)
![02-dashboard](screenshots/02-dashboard.png)
![03-trades](screenshots/03-trades.png)
![04-analytics](screenshots/04-analytics.png)
