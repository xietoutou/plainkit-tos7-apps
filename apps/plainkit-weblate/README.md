# Weblate for TerraMaster TOS 7

Docker app package of [Weblate](https://github.com/WeblateOrg/weblate) for the TOS 7 App Center.
Upstream project: https://github.com/WeblateOrg/weblate (GPL-3.0 license). Images: `weblate/weblate:2026.12.1.0`, `postgres:16.16-alpine3.25`, `redis:8.12.2`, `alpine:3.25.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon is the upstream Weblate logo (weblate/static/weblate.svg), unchanged.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Weblate, GPL-3.0 license, source code at https://github.com/WeblateOrg/weblate.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18111` | Web UI access (container port mapped to host port 18111) |
| File System: `DockerAppData/plainkit-weblate/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-weblate/`:

- `data -> /app/data (translation repositories, settings, generated Django secret)`
- `cache -> /app/cache (static files and caches)`
- `db -> /var/lib/postgresql/data (PostgreSQL database)`
- `redis -> /data (Redis task queue and cache)`
- `config -> /config (weblate.env: site address, outgoing e-mail and a few options, read at start)`
- `login -> /login (initial password of the admin user, generated on first start)`
- `secrets -> /secrets (database and Redis passwords, generated on first start)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-translation-editor](screenshots/01-translation-editor.png)
![02-languages](screenshots/02-languages.png)
![03-sign-in](screenshots/03-sign-in.png)
![04-users](screenshots/04-users.png)
