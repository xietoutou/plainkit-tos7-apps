# OmniTools for TerraMaster TOS 7

Docker app package of [OmniTools](https://github.com/iib0011/omni-tools) for the TOS 7 App Center.
Upstream project: https://github.com/iib0011/omni-tools (MIT license). Images: `iib0011/omni-tools:0.7.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon is the upstream OmniTools squirrel (web-app-manifest-512x512.png; upstream ships no plain vector logo), traced into a plain vector SVG outline with a blue gradient.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: OmniTools, MIT license, source code at https://github.com/iib0011/omni-tools.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18083` | Web UI access (container port mapped to host port 18083) |
| File System: None | Static web app, no data is stored on the NAS |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

This app mounts no volumes and writes nothing to the NAS. OmniTools processes every file inside the user's browser; nothing is uploaded to or stored on the NAS.

## Screenshots

![01-home](screenshots/01-home.png)
![02-json](screenshots/02-json.png)
![03-image-resize](screenshots/03-image-resize.png)
![04-pdf-merge](screenshots/04-pdf-merge.png)
![05-video-flip](screenshots/05-video-flip.png)
