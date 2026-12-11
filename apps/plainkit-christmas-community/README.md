# Christmas Community for TerraMaster TOS 7

Docker app package of [Christmas Community](https://github.com/Wingysam/Christmas-Community) for the TOS 7 App Center.
Upstream project: https://github.com/Wingysam/Christmas-Community (AGPL-3.0 license). Images: `wingysam/christmas-community:1.42.1`, `alpine:3.25.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon is the upstream Christmas Community logo (src/static/img/logo.png) redrawn as SVG with the same shapes and colours, on a white rounded square.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Christmas Community, AGPL-3.0 license, source code at https://github.com/Wingysam/Christmas-Community.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18112` | Web UI access (container port mapped to host port 18112) |
| File System: `DockerAppData/plainkit-christmas-community/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-christmas-community/`:

- `data -> /data (PouchDB databases for users, sessions and uploads)`
- `secrets -> /secrets (session key, generated on first start)`
- `login -> /login (password of the first administrator, generated on first start)`

No files are written outside the application data root.

## Screenshots

![01-login](screenshots/01-login.png)
![02-my-wishlist](screenshots/02-my-wishlist.png)
![03-pledge-a-gift](screenshots/03-pledge-a-gift.png)
![04-invite-link](screenshots/04-invite-link.png)
