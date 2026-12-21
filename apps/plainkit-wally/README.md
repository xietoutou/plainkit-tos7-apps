# Wally for TerraMaster TOS 7

Docker app package of [Wally](https://github.com/polius/Wally) for the TOS 7 App Center.
Upstream project: https://github.com/polius/Wally (MIT license). Images: `poliuscorp/wally:2.5.6` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a wallet with a coin and a small bar chart). It is not the Wally logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Wally, MIT license, source code at https://github.com/polius/Wally.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18233` | Web UI access (container port mapped to host port 18233) |
| File System: `DockerAppData/plainkit-wally/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-wally/`:

- `data -> /wally/data (SQLite database wally.db and nightly backups)`
- `login -> /login (login.txt with the first person and the household password)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Wally keeps the household's people, transactions, recurring rules, budgets, categories, settings, sessions and API keys (hashed) in a SQLite database in data/wally.db, with up to 14 nightly backups in data/backups. The household password is stored as a bcrypt hash, login/ holds the first password. Wally connects to no other host and has no telemetry or update check: no bank connection, everything is typed in or imported by you. Only the API documentation page (/api/docs, not part of the app) loads its scripts from cdn.jsdelivr.net when somebody opens it.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-summary](screenshots/01-summary.png)
![02-transactions](screenshots/02-transactions.png)
![03-budget](screenshots/03-budget.png)
![04-recurring](screenshots/04-recurring.png)
![05-add-expense](screenshots/05-add-expense.png)
![06-settings-people](screenshots/06-settings-people.png)
![07-phone](screenshots/07-phone.png)
