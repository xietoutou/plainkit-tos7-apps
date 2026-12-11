# DVinyl for TerraMaster TOS 7

Docker app package of [DVinyl](https://github.com/Kyonew/DVinyl) for the TOS 7 App Center.
Upstream project: https://github.com/Kyonew/DVinyl (MIT license). Images: `kyonew/dvinyl:4.0.1`, `alpine:3.25.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon is the upstream DVinyl logo (src/public/ressources/icone-512.png) traced to SVG in its original colours and simplified to fit the store icon limits (50 KB, 50 elements), so its smooth gradients become flat colour bands.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: DVinyl, MIT license, source code at https://github.com/Kyonew/DVinyl.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18110` | Web UI access (container port mapped to host port 18110) |
| File System: `DockerAppData/plainkit-dvinyl/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-dvinyl/`:

- `data -> /app/data (SQLite database, settings and backups)`
- `uploads -> /app/public/uploads (covers and photos)`
- `config -> /config (keys.env with optional metadata API keys, read at start)`
- `login -> /login (setup token for the first-run page, generated on first start)`
- `secrets -> /secrets (JWT and session keys, generated on first start)`

No files are written outside the application data root.

## Screenshots

![01-first-run-setup](screenshots/01-first-run-setup.png)
![02-collection](screenshots/02-collection.png)
![03-book-search](screenshots/03-book-search.png)
![04-invite-link](screenshots/04-invite-link.png)
