# DOStalgia for TerraMaster TOS 7

Docker app package of [DOStalgia](https://github.com/droideparanoico/dostalgia) for the TOS 7 App Center.
Upstream project: https://github.com/droideparanoico/dostalgia (MIT license). Images: `droideparanoico/dostalgia:0.1.4`, `nginxinc/nginx-unprivileged:1.31.7-alpine3.24` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a joystick). It is not the DOStalgia logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: DOStalgia, MIT license, source code at https://github.com/droideparanoico/dostalgia.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18245` | Web UI access (container port mapped to host port 18245) |
| File System: `DockerAppData/plainkit-dostalgia/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-dostalgia/`:

- `data -> /data (games/, artwork/, saves/, and .tmp/ for uploads being unpacked)`
- `config -> /config (login.txt with the sign-in, igdb.txt with optional Twitch keys)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
DOStalgia keeps in data/: the uploaded games as js-dos bundles with a game.json each (title, year, genre, developer, publisher, description, executables), cover art and screenshots when IGDB is used, and the in-game saves the browser sends. It has no user accounts, no database and no analytics. config/login.txt holds the sign-in in plain text (600), the sign-in gate keeps only a SHA-512 crypt hash in memory. config/igdb.txt (600) holds your Twitch keys if you add them. The pages load the Press Start 2P font from Google Fonts (fonts.googleapis.com, fonts.gstatic.com) and the Play page loads js-dos from v8.js-dos.com. With IGDB keys the app contacts id.twitch.tv and api.igdb.com with the titles you look up and downloads images from images.igdb.com, game pages can then show YouTube videos listed by IGDB. In the test the containers made no other connections.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-library](screenshots/01-library.png)
![02-play](screenshots/02-play.png)
![03-game](screenshots/03-game.png)
![04-edit](screenshots/04-edit.png)
![05-phone](screenshots/05-phone.png)
