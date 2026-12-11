# OliveTin for TerraMaster TOS 7

Docker app package of [OliveTin](https://github.com/OliveTin/OliveTin) for the TOS 7 App Center.
Upstream project: https://github.com/OliveTin/OliveTin (AGPL-3.0 license). Images: `jamesread/olivetin:3000.24.1` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon is the upstream OliveTin logo (logo.svg in the repository root) with Inkscape metadata removed; shapes and colours unchanged.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: OliveTin, AGPL-3.0 license, source code at https://github.com/OliveTin/OliveTin.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `11337` | Web UI access (container port mapped to host port 11337) |
| File System: `DockerAppData/plainkit-olivetin/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-olivetin/`:

- `config -> /config (config.yaml with the actions, created on first start; OliveTin's own session and web UI files)`

No files are written outside the application data root.

## Screenshots

![01-actions](screenshots/01-actions.png)
![02-arguments](screenshots/02-arguments.png)
![03-ping-output](screenshots/03-ping-output.png)
![04-website](screenshots/04-website.png)
![05-logs](screenshots/05-logs.png)
![06-custom-action](screenshots/06-custom-action.png)
![07-after-reinstall](screenshots/07-after-reinstall.png)
