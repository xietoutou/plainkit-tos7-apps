# Sportarr for TerraMaster TOS 7

Docker app package of [Sportarr](https://github.com/Sportarr/Sportarr) for the TOS 7 App Center.
Upstream project: https://github.com/Sportarr/Sportarr (GPL-3.0 license). Images: `sportarr/sportarr:4.1.13.1123` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon is the upstream Sportarr logo (Logo/red/1024-red.svg), with only the XML header and metadata removed.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Sportarr, GPL-3.0 license, source code at https://github.com/Sportarr/Sportarr.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `11867` | Web UI access (container port mapped to host port 11867) |
| File System: `DockerAppData/plainkit-sportarr/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-sportarr/`:

- `config -> /config (database, settings, logs and backups)`
- `downloads -> /downloads (folder for the download client's finished files)`
- `sports -> /sports (the organised sports library; add it as the root folder)`

No files are written outside the application data root.

## Screenshots

![01-setup-security](screenshots/01-setup-security.png)
![02-root-folder](screenshots/02-root-folder.png)
![03-add-league](screenshots/03-add-league.png)
![04-leagues](screenshots/04-leagues.png)
![05-league-events](screenshots/05-league-events.png)
