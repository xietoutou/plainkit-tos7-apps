# Vane for TerraMaster TOS 7

Docker app package of [Vane](https://github.com/ItzCrazyKns/Vane) for the TOS 7 App Center.
Upstream project: https://github.com/ItzCrazyKns/Vane (MIT license). Images: `itzcrazykns1337/vane:slim-v1.12.2`, `searxng/searxng:2026.12.6-410179429`, `alpine:3.25.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon is the upstream Vane icon (public/icon.png), traced to vector paths and placed on a white rounded square.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Vane, MIT license, source code at https://github.com/ItzCrazyKns/Vane.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18100` | Web UI access (container port mapped to host port 18100) |
| File System: `DockerAppData/plainkit-vane/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-vane/`:

- `data -> /home/vane/data (settings in config.json, chats in db.sqlite, uploaded files in uploads)`
- `models -> /home/vane/node_modules/@huggingface/transformers/.cache (download cache of the built-in embedding models)`
- `searxng -> /etc/searxng (SearXNG settings with a random secret key, written on first start)`

No files are written outside the application data root.

## Screenshots

![01-connections](screenshots/01-connections.png)
![02-select-models](screenshots/02-select-models.png)
![03-home](screenshots/03-home.png)
![04-web-answer](screenshots/04-web-answer.png)
![05-document-answer](screenshots/05-document-answer.png)
![06-discover](screenshots/06-discover.png)
![07-library](screenshots/07-library.png)
![08-after-reinstall](screenshots/08-after-reinstall.png)
