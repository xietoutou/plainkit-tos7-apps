# ZNC for TerraMaster TOS 7

Docker app package of [ZNC](https://github.com/znc/znc) for the TOS 7 App Center.
Upstream project: https://github.com/znc/znc (Apache-2.0 license). Images: `znc:1.10.3-slim` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a chat bubble with a hash sign above a server). It is not the ZNC logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: ZNC, Apache-2.0 license, source code at https://github.com/znc/znc.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18144` | Web UI access (container port mapped to host port 18144) |
| File System: `DockerAppData/plainkit-znc/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-znc/`:

- `data -> /znc-data (configs/znc.conf, users with their networks, logs and module data)`
- `login -> /login (first password of admin, and the place for the reset-admin-password file)`

No files are written outside the application data root.

## Screenshots

![01-user](screenshots/01-user.png)
![02-network](screenshots/02-network.png)
![03-traffic](screenshots/03-traffic.png)
