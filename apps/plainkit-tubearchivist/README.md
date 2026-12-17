# Tube Archivist for TerraMaster TOS 7

Docker app package of [Tube Archivist](https://github.com/tubearchivist/tubearchivist) for the TOS 7 App Center.
Upstream project: https://github.com/tubearchivist/tubearchivist (GPL-3.0 license). Images: `bbilly1/tubearchivist:v0.6.1`, `elasticsearch:9.5.7`, `redis:8.12.2`, `alpine:3.25.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon is the upstream Tube Archivist logo (assets/tube-archivist-logo-dark.svg) placed on a dark rounded square.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Tube Archivist, GPL-3.0 license, source code at https://github.com/tubearchivist/tubearchivist.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18101` | Web UI access (container port mapped to host port 18101) |
| File System: `DockerAppData/plainkit-tubearchivist/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-tubearchivist/`:

- `youtube -> /youtube (downloaded videos, one folder per channel)`
- `cache -> /cache (thumbnails, channel art, subtitles cache and backups)`
- `es -> /usr/share/elasticsearch/data (Elasticsearch search index and snapshots)`
- `redis -> /data (Redis task queue and task status)`
- `secrets -> /secrets (random Elasticsearch password, written on first start)`
- `login -> /login (admin-password.txt with the generated admin password)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-default-password-refused](screenshots/01-default-password-refused.png)
![02-download-queue](screenshots/02-download-queue.png)
![03-library](screenshots/03-library.png)
![04-player](screenshots/04-player.png)
![05-after-reinstall](screenshots/05-after-reinstall.png)
