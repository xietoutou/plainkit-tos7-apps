# Euterpe for TerraMaster TOS 7

Docker app package of [Euterpe](https://github.com/ironsmile/euterpe) for the TOS 7 App Center.
Upstream project: https://github.com/ironsmile/euterpe (GPL-3.0 license). Images: `ironsmile/euterpe:v1.6.4` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a lyre with a music note). It is not a Euterpe logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: euterpe, GPL-3.0 license, source code at https://github.com/ironsmile/euterpe.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18216` | Web UI access (container port mapped to host port 18216) |
| File System: `DockerAppData/plainkit-euterpe/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-euterpe/`:

- `music -> /music (read-only, the music library: put files here)`
- `data -> /data (.euterpe: euterpe.db library database, .plainkit: marker of the last applied login file)`
- `secrets -> /secrets (config.json with the settings, jwt_secret: key for sign-in tokens, owner-only)`
- `login -> /login (admin-password.txt with the account name and password)`
- `etc -> /etc (read-only, a copy of the image's /etc with a passwd entry for user 1000, made at every start)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Euterpe keeps its library database in data/.euterpe/euterpe.db: artists, albums, tracks with their file paths, play counts and last played times, and cover images read from the album folders. The music folder is mounted read-only. secrets/ holds the settings file with the account name and password (Euterpe needs the password itself for Subsonic token sign-in) and the key that signs sign-in tokens, owner-only. login/ holds the name and password. The access log is off, so page visits and client addresses are not logged. Online artwork lookups (MusicBrainz, Cover Art Archive, Discogs) are off: Euterpe makes no outbound connections, and the pages load nothing from other hosts (checked).
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-player](screenshots/01-player.png)
![02-search](screenshots/02-search.png)
![03-artist](screenshots/03-artist.png)
![04-signin](screenshots/04-signin.png)
