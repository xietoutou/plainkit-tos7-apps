# Airstation for TerraMaster TOS 7

Docker app package of [Airstation](https://github.com/cheatsnake/airstation) for the TOS 7 App Center.
Upstream project: https://github.com/cheatsnake/airstation (MIT license). Images: `cheatsnake/airstation:1.4.1` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a radio mast sending waves over a music note). It is not the Airstation logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Airstation, MIT license, source code at https://github.com/cheatsnake/airstation.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18232` | Web UI access (container port mapped to host port 18232) |
| File System: `DockerAppData/plainkit-airstation/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-airstation/`:

- `data -> /app/storage (SQLite database, sign-in key)`
- `music -> /app/static (uploaded tracks and stream parts)`
- `login -> /login (login.txt with the secret key of the studio)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Airstation keeps the library, queue, playlists, playback history and station settings in a SQLite database in data/, the uploaded tracks in music/tracks and the stream parts in music/tmp. data/.plainkit/jwt-sign is the key that signs the studio sign-ins, login/ holds the secret key of the studio. Listeners are counted while they listen, nothing about them is stored. Airstation connects to no other host: there is no update check or telemetry and the studio loads no fonts from other hosts. Only the player theme Misty forest, when chosen, makes the player load a background picture from images.unsplash.com.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-player](screenshots/01-player.png)
![02-player-menu](screenshots/02-player-menu.png)
![03-studio](screenshots/03-studio.png)
![04-playlists](screenshots/04-playlists.png)
![05-settings](screenshots/05-settings.png)
![06-player-phone](screenshots/06-player-phone.png)
