# TREK for TerraMaster TOS 7

Docker app package of [TREK](https://github.com/liketrek/TREK) for the TOS 7 App Center.
Upstream project: https://github.com/liketrek/TREK (AGPL-3.0 license). Images: `mauriceboe/trek:5.3.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon is the unmodified upstream TREK app icon (client/public/icons/icon.svg). TREK name and logo are used as allowed by upstream TRADEMARKS.md for redistributing the unmodified official image.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: TREK, AGPL-3.0 license, source code at https://github.com/liketrek/TREK.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18104` | Web UI access (container port mapped to host port 18104) |
| File System: `DockerAppData/plainkit-trek/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-trek/`:

- `data -> /app/data (SQLite database, encryption and session keys, logs and built-in backups)`
- `uploads -> /app/uploads (photos, covers, avatars and trip files)`
- `login -> /login (initial admin password, generated on first start and only used then)`

No files are written outside the application data root.

## Screenshots

![01-first-login](screenshots/01-first-login.png)
![02-dashboard](screenshots/02-dashboard.png)
![03-trip-after-reinstall](screenshots/03-trip-after-reinstall.png)
