# Leafplayer for TerraMaster TOS 7

Docker app package of [Leafplayer](https://github.com/paulschwoerer/leafplayer) for the TOS 7 App Center.
Upstream project: https://github.com/paulschwoerer/leafplayer (MIT license). Images: `paulschwoerer/leafplayer:1.4.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a record with a leaf and a note). It is not the Leafplayer logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Leafplayer, MIT license, source code at https://github.com/paulschwoerer/leafplayer.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18221` | Web UI access (container port mapped to host port 18221) |
| File System: `DockerAppData/plainkit-leafplayer/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-leafplayer/`:

- `data -> /app/.local (storage.db, thumbnails, .plainkit: marker of the last applied login file)`
- `music -> /music (your music, read-only)`
- `secrets -> /secrets (app_secret, generated on first start, owner-only)`
- `login -> /login (admin-password.txt with the account name and password)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Leafplayer keeps its data in data/: storage.db (accounts with password hashes, sign-in sessions with browser name, system name and last use, search history, and the library index with file paths, tags and lengths) and thumbnails/ (covers resized from your music). secrets/app_secret signs the tokens for cover pictures. login/ holds the account name and password. music/ is mounted read-only. Leafplayer makes no connections, and the pages load nothing from other hosts (checked).
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-explore](screenshots/01-explore.png)
![02-now-playing](screenshots/02-now-playing.png)
![03-queue](screenshots/03-queue.png)
![04-artists](screenshots/04-artists.png)
![05-search](screenshots/05-search.png)
![06-settings](screenshots/06-settings.png)
![07-signin](screenshots/07-signin.png)
