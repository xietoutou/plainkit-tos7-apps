# CTFd for TerraMaster TOS 7

Docker app package of [CTFd](https://github.com/CTFd/CTFd) for the TOS 7 App Center.
Upstream project: https://github.com/CTFd/CTFd (Apache-2.0 license). Images: `ctfd/ctfd:3.8.9` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon is the flag-and-keyhole "d" from the upstream CTFd logo (CTFd/themes/core/static/img/logo.png), cropped to a square and traced into a plain vector SVG.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: CTFd, Apache-2.0 license, source code at https://github.com/CTFd/CTFd.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18000` | Web UI access (container port mapped to host port 18000) |
| File System: `DockerAppData/plainkit-ctfd/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-ctfd/`:

- `data -> /var/data (SQLite database ctfd.db and the session signing key, created on first start)`
- `uploads -> /var/uploads (challenge files and uploaded images)`
- `logs -> /var/log/CTFd (login, registration and submission logs)`

No files are written outside the application data root.

## Screenshots

![01-setup](screenshots/01-setup.png)
![02-setup-admin](screenshots/02-setup-admin.png)
![03-new-challenge](screenshots/03-new-challenge.png)
![04-solve](screenshots/04-solve.png)
![05-scoreboard](screenshots/05-scoreboard.png)
