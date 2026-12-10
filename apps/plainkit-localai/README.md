# LocalAI for TerraMaster TOS 7

Docker app package of [LocalAI](https://github.com/mudler/LocalAI) for the TOS 7 App Center.
Upstream project: https://github.com/mudler/LocalAI (MIT license). Images: `localai/localai:v5.2.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon is the upstream project's logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: LocalAI, MIT license, source code at https://github.com/mudler/LocalAI.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18080` | Web UI access (container port mapped to host port 18080) |
| File System: `DockerAppData/plainkit-localai/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-localai/`:

- `models -> /models (downloaded AI models)`
- `backends -> /backends (inference backends downloaded on first start)`
- `data -> /data (runtime data, generated images and audio)`
- `configuration -> /configuration (settings changed in the web UI)`

No files are written outside the application data root.

## Screenshots

![01-home](screenshots/01-home.png)
![02-models](screenshots/02-models.png)
![03-chat](screenshots/03-chat.png)
