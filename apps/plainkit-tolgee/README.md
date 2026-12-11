# Tolgee for TerraMaster TOS 7

Docker app package of [Tolgee](https://github.com/tolgee/tolgee-platform) for the TOS 7 App Center.
Upstream project: https://github.com/tolgee/tolgee-platform (Apache-2.0 license). Images: `tolgee/tolgee:v3.256.5`, `postgres:16.16-alpine3.25`, `alpine:3.25.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon is the unmodified upstream Tolgee favicon (webapp/public/favicon.svg), only its width and height attributes enlarged.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Tolgee, Apache-2.0 license, source code at https://github.com/tolgee/tolgee-platform.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18106` | Web UI access (container port mapped to host port 18106) |
| File System: `DockerAppData/plainkit-tolgee/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-tolgee/`:

- `db -> /var/lib/postgresql/data (PostgreSQL database with users, projects, keys, translations and history)`
- `data -> /data (uploaded screenshots, avatars and other files)`
- `secrets -> /secrets (database password and sign-in token key, generated on first start)`
- `login -> /login (initial admin password, generated on first start)`

No files are written outside the application data root.

## Screenshots

![01-sign-in](screenshots/01-sign-in.png)
![02-projects](screenshots/02-projects.png)
![03-translations-after-reinstall](screenshots/03-translations-after-reinstall.png)
