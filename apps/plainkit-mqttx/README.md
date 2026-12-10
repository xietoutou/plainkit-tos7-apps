# MQTTX Web for TerraMaster TOS 7

Docker app package of [MQTTX Web](https://github.com/emqx/MQTTX) for the TOS 7 App Center.
Upstream project: https://github.com/emqx/MQTTX (Apache-2.0 license). Images: `emqx/mqttx-web:v1.13.3` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon is the upstream MQTTX logo, redrawn as SVG (upstream only ships PNG).

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: MQTTX Web, Apache-2.0 license, source code at https://github.com/emqx/MQTTX.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18883` | Web UI access (container port mapped to host port 18883) |
| File System: None | Static web app, no data is stored on the NAS |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

This app mounts no volumes and writes nothing to the NAS. MQTTX Web saves connections and message history in the user's browser (IndexedDB).

## Screenshots

![01-start](screenshots/01-start.png)
![02-new-connection](screenshots/02-new-connection.png)
![03-publish-subscribe](screenshots/03-publish-subscribe.png)
