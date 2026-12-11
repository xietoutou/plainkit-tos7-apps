# LedgerSMB for TerraMaster TOS 7

Docker app package of [LedgerSMB](https://github.com/ledgersmb/LedgerSMB) for the TOS 7 App Center.
Upstream project: https://github.com/ledgersmb/LedgerSMB (GPL-2.0 license). Images: `ledgersmb/ledgersmb:1.13.9`, `postgres:16.16-alpine3.25`, `alpine:3.25.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon is the upstream LedgerSMB favicon (UI/faviconHiRes.svg), unchanged.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: LedgerSMB, GPL-2.0 license, source code at https://github.com/ledgersmb/LedgerSMB.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18116` | Web UI access (container port mapped to host port 18116) |
| File System: `DockerAppData/plainkit-ledgersmb/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-ledgersmb/`:

- `db -> /var/lib/postgresql/data (PostgreSQL: every company database, its users, templates and attached files)`
- `login -> /login (password of the PostgreSQL administrator postgres, generated on first start, used on setup.pl)`

No files are written outside the application data root.

## Screenshots

![01-login](screenshots/01-login.png)
![02-setup](screenshots/02-setup.png)
![03-journal](screenshots/03-journal.png)
![04-trial-balance](screenshots/04-trial-balance.png)
![05-user-permissions](screenshots/05-user-permissions.png)
