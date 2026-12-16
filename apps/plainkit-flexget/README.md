# FlexGet for TerraMaster TOS 7

Docker app package of [FlexGet](https://github.com/Flexget/Flexget) for the TOS 7 App Center.
Upstream project: https://github.com/Flexget/Flexget (MIT license). Images: `flexget/flexget:3.22.23` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a feed symbol and a download arrow over a tray). It is not the FlexGet logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: FlexGet, MIT license, source code at https://github.com/Flexget/Flexget.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18164` | Web UI access (container port mapped to host port 18164) |
| File System: `DockerAppData/plainkit-flexget/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-flexget/`:

- `config -> /config (config.yml with the tasks, timezone, the FlexGet database db-config.sqlite with seen entries, series progress and history, flexget.log)`
- `downloads -> /downloads (files saved by the download plugin)`
- `login -> /login (admin-password.txt, the password of the web UI user flexget)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
FlexGet keeps its configuration, its database of what it already took and its history in the config folder on the NAS, and sends no usage data. Tasks contact only the feeds, sites, indexers and download clients written in the config. Outside services used by the web UI: when it opens, the server asks pypi.org (Python Package Index) for the newest FlexGet version (no user data is sent). The Series page sends the names of the shows in your series lists to TheTVDB (thetvdb.com), Trakt (trakt.tv) and TVMaze (tvmaze.com) to show their details and pictures. The browser loads the Material Icons font from fonts.googleapis.com (Google).
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-login](screenshots/01-login.png)
![02-config](screenshots/02-config.png)
![03-execute](screenshots/03-execute.png)
![04-tasks](screenshots/04-tasks.png)
![05-history](screenshots/05-history.png)
![06-log](screenshots/06-log.png)
