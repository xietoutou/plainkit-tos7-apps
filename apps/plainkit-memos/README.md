# Memos for TerraMaster TOS 7

Docker app package of [Memos](https://github.com/usememos/memos) for the TOS 7 App Center.
Upstream project: https://github.com/usememos/memos (MIT license). Images: `neosmemo/memos:26.11.3` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon is the upstream project's logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Memos, MIT license, source code at https://github.com/usememos/memos.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `15230` | Web UI access (container port mapped to host port 15230) |
| File System: `DockerAppData/plainkit-memos/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-memos/`:

- `data -> /var/opt/memos (SQLite database and uploaded attachments)`

No files are written outside the application data root.
