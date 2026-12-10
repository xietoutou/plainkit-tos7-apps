# PicoClaw for TerraMaster TOS 7

Docker app package of [PicoClaw](https://github.com/sipeed/picoclaw) for the TOS 7 App Center.
Upstream project: https://github.com/sipeed/picoclaw (MIT license). Images: `sipeed/picoclaw:v0.3.1-launcher` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon is the upstream PicoClaw logo (favicon.svg from its web UI), traced into a plain vector SVG.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: PicoClaw, MIT license, source code at https://github.com/sipeed/picoclaw.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18800` | Web UI access (container port mapped to host port 18800) |
| File System: `DockerAppData/plainkit-picoclaw/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-picoclaw/`:

- `data -> /data (configuration, dashboard password, agent workspace, memory and logs)`

No files are written outside the application data root.

## Screenshots

![01-setup-password](screenshots/01-setup-password.png)
![02-test-connection](screenshots/02-test-connection.png)
![03-chat](screenshots/03-chat.png)
