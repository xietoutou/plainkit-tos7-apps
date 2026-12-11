# Zipline for TerraMaster TOS 7

Docker app package of [Zipline](https://github.com/diced/zipline) for the TOS 7 App Center.
Upstream project: https://github.com/diced/zipline (MIT license). Images: `diced/zipline:4.8.4`, `postgres:16.16-alpine3.25`, `alpine:3.25.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon is the upstream Zipline favicon (a gradient "zip" on a dark circle, public/favicon-512x512.png; upstream ships no vector logo), traced into a plain vector SVG with the same gradient colours.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Zipline, MIT license, source code at https://github.com/diced/zipline.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `13300` | Web UI access (container port mapped to host port 13300) |
| File System: `DockerAppData/plainkit-zipline/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-zipline/`:

- `uploads -> /zipline/uploads (uploaded files)`
- `public -> /zipline/public (custom public assets)`
- `themes -> /zipline/themes (custom dashboard themes)`
- `db -> /var/lib/postgresql/data (PostgreSQL database with users, file records, short links, folders and settings)`
- `secrets -> /secrets (random database password and session secret, created on first start, owner-only)`

No files are written outside the application data root.

## Screenshots

![01-setup](screenshots/01-setup.png)
![02-dashboard](screenshots/02-dashboard.png)
![03-upload](screenshots/03-upload.png)
![04-files](screenshots/04-files.png)
![05-public-file](screenshots/05-public-file.png)
![06-urls](screenshots/06-urls.png)
![07-after-reinstall](screenshots/07-after-reinstall.png)
