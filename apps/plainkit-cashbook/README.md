# Cashbook for TerraMaster TOS 7

Docker app package of [Cashbook](https://github.com/dingdangdog/cashbook) for the TOS 7 App Center.
Upstream project: https://github.com/dingdangdog/cashbook (MIT license). Images: `dingdangdog/cashbook:4.3.14`, `postgres:18.7-alpine3.25`, `alpine:3.25.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (an open ledger with a coin). It is not the Cashbook logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Cashbook, MIT license, source code at https://github.com/dingdangdog/cashbook.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18230` | Web UI access (container port mapped to host port 18230) |
| File System: `DockerAppData/plainkit-cashbook/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-cashbook/`:

- `data -> /app/data (receipt pictures)`
- `db -> /var/lib/postgresql (PostgreSQL database with users, books and entries)`
- `login -> /login (admin-password.txt with the admin back end user name and password)`
- `secrets -> /secrets (generated database password and sign-in key)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Cashbook keeps the users (salted password hashes), books, income and expense entries, budgets and settings in its own PostgreSQL database (db/), and the receipt pictures in data/images. login/ holds the admin back end user name and password, secrets/ the generated database password and the key that signs the sign-in tokens. The app connects only to its own database. The update check (GitHub) is switched off and the pages load nothing from other hosts. Bill imports are read from the CSV files you upload.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-calendar](screenshots/01-calendar.png)
![02-analysis](screenshots/02-analysis.png)
![03-flows](screenshots/03-flows.png)
![04-budget](screenshots/04-budget.png)
![05-books](screenshots/05-books.png)
![06-admin-users](screenshots/06-admin-users.png)
![07-admin-settings](screenshots/07-admin-settings.png)
