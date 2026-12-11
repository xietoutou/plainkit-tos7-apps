# Flagsmith for TerraMaster TOS 7

Docker app package of [Flagsmith](https://github.com/Flagsmith/flagsmith) for the TOS 7 App Center.
Upstream project: https://github.com/Flagsmith/flagsmith (BSD-3-Clause license). Images: `flagsmith/flagsmith:2.299.0`, `postgres:16.16-alpine3.25`, `alpine:3.25.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon is the unmodified upstream Flagsmith logo (docs/static/img/logo.svg).

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Flagsmith, BSD-3-Clause license, source code at https://github.com/Flagsmith/flagsmith.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18105` | Web UI access (container port mapped to host port 18105) |
| File System: `DockerAppData/plainkit-flagsmith/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-flagsmith/`:

- `db -> /var/lib/postgresql/data (PostgreSQL database with users, organisations, projects, flags and audit log)`
- `secrets -> /secrets (database password and Django keys, generated on first start)`
- `login -> /login (initial admin password, generated on first start and only used then)`

No files are written outside the application data root.

## Screenshots

![01-sign-in](screenshots/01-sign-in.png)
![02-organisation](screenshots/02-organisation.png)
![03-flag-after-reinstall](screenshots/03-flag-after-reinstall.png)
