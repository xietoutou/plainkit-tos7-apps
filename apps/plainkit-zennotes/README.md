# ZenNotes for TerraMaster TOS 7

Docker app package of [ZenNotes](https://github.com/ZenNotes/zennotes) for the TOS 7 App Center.
Upstream project: https://github.com/ZenNotes/zennotes (MIT license). Images: `adibhanna/zennotes:2.98.0`, `alpine:3.25.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon is the upstream ZenNotes logo, redrawn as SVG (upstream only ships PNG). The server image is built from https://github.com/ZenNotes/znserver (MIT). A small alpine:3.25.0 helper container creates a random access token on first start, because the server refuses to start without one.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: ZenNotes, MIT license, source code at https://github.com/ZenNotes/zennotes.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `17878` | Web UI access (container port mapped to host port 17878) |
| File System: `DockerAppData/plainkit-zennotes/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-zennotes/`:

- `vault -> /workspace (your notes as Markdown files)`
- `data -> /data (server settings, sessions and the generated auth-token)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-sign-in](screenshots/01-sign-in.png)
![02-home](screenshots/02-home.png)
![03-note-split](screenshots/03-note-split.png)
