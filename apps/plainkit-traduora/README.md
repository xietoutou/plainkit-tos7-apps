# Traduora for TerraMaster TOS 7

Docker app package of [Traduora](https://github.com/ever-co/traduora) for the TOS 7 App Center.
Upstream project: https://github.com/ever-co/traduora (AGPL-3.0 license). Images: `traduora/traduora:v0.23.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (two speech bubbles with A and 文). It is not the Traduora logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Traduora, AGPL-3.0 license, source code at https://github.com/ever-co/traduora.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18118` | Web UI access (container port mapped to host port 18118) |
| File System: `DockerAppData/plainkit-traduora/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-traduora/`:

- `data -> /data (SQLite database traduora.sqlite3 with projects, terms, translations, users and API clients, and .tr_secret, the token signing secret)`
- `login -> /login (first password of the admin account admin@example.com, generated on first start)`

No files are written outside the application data root.

## Screenshots

![01-login](screenshots/01-login.png)
![02-locales](screenshots/02-locales.png)
![03-translate](screenshots/03-translate.png)
![04-import](screenshots/04-import.png)
![05-invite](screenshots/05-invite.png)
![06-export](screenshots/06-export.png)
