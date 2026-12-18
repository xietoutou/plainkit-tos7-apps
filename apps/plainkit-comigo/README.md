# Comigo for TerraMaster TOS 7

Docker app package of [Comigo](https://github.com/yumenaka/comigo) for the TOS 7 App Center.
Upstream project: https://github.com/yumenaka/comigo (MIT license). Images: `yumenaka/comigo:v1.3.9`, `nginxinc/nginx-unprivileged:1.31.7-alpine3.24` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (an open comic book with a speech bubble). It is not the Comigo logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Comigo, MIT license, source code at https://github.com/yumenaka/comigo.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18183` | Web UI access (container port mapped to host port 18183) |
| File System: `DockerAppData/plainkit-comigo/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-comigo/`:

- `books -> /data (your comics and books, uploads also go here)`
- `config -> /config (config.toml with the settings and the sign-in, scanned book data in metadata, temporary files in tmp)`
- `login -> /login (admin-password.txt, the sign-in of the administrator)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Comigo keeps its data on the NAS: the books in books, and in config the settings file config.toml (including the sign-in user and password, stored as plain text as upstream does), the scanned book data and a temporary folder. The web pages load nothing from other sites. Comigo contacts api.github.com only when Check for updates is clicked in the settings. Remote libraries (SMB, SFTP, WebDAV, other Comigo servers) and Tailscale are contacted only when set up in the settings. Upstream's GitHub download proxy (/get.sh and /yumenaka/, open without sign-in) is blocked in this package.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-sign-in](screenshots/01-sign-in.png)
![02-bookshelf](screenshots/02-bookshelf.png)
![03-reading](screenshots/03-reading.png)
![04-settings](screenshots/04-settings.png)
