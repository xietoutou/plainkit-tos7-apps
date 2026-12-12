# Rustrak for TerraMaster TOS 7

Docker app package of [Rustrak](https://github.com/rustrak/rustrak) for the TOS 7 App Center.
Upstream project: https://github.com/rustrak/rustrak (AGPL-3.0-only license). Images: `rustrak/rustrak-server:v0.39.0`, `php:8.4.28-cli-alpine3.25`, `busybox:1.37.0-musl` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a bug with a pulse line). It is not the Rustrak logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Rustrak, AGPL-3.0-only license, source code at https://github.com/rustrak/rustrak.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18126` | Web UI access (container port mapped to host port 18126) |
| File System: `DockerAppData/plainkit-rustrak/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-rustrak/`:

- `data -> /data (SQLite database with projects, issues, events, users and settings, plus source maps, the ingest queue and plugins)`
- `secrets -> /secrets (session key and the first administrator password, generated on first start, owner-only)`
- `login -> /login (first password of admin@rustrak.local, and the place for the reset-admin-password file)`
- `config -> /config (public-url.txt: the address used in the DSN of each project)`
- `launcher -> /launcher (a copy of BusyBox from the busybox image, used to start the server)`

No files are written outside the application data root.

## Screenshots

![01-issues](screenshots/01-issues.png)
![02-stack-trace](screenshots/02-stack-trace.png)
![03-project-overview](screenshots/03-project-overview.png)
![04-sdk-dsn](screenshots/04-sdk-dsn.png)
