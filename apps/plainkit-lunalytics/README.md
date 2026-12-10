# Lunalytics for TerraMaster TOS 7

Docker app package of [Lunalytics](https://github.com/KSJaay/Lunalytics) for the TOS 7 App Center.
Upstream project: https://github.com/KSJaay/Lunalytics (AGPL-3.0 license). Images: `ksjaay/lunalytics:0.10.24` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon is the upstream project's logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Lunalytics, AGPL-3.0 license, source code at https://github.com/KSJaay/Lunalytics.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `12308` | Web UI access (container port mapped to host port 12308) |
| File System: `DockerAppData/plainkit-lunalytics/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-lunalytics/`:

- `data -> /app/data (config.json and the SQLite database)`
- `logs -> /app/logs (application logs)`

No files are written outside the application data root.

## Screenshots

![01-login](screenshots/01-login.png)
![02-http-monitor](screenshots/02-http-monitor.png)
![03-ping-monitor](screenshots/03-ping-monitor.png)
![04-add-monitor](screenshots/04-add-monitor.png)
