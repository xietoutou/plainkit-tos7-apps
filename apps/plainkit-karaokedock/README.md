# KaraokeDock for TerraMaster TOS 7

Docker app package of [KaraokeDock](https://github.com/haggardj2/KaraokeDock) for the TOS 7 App Center.
Upstream project: https://github.com/haggardj2/KaraokeDock (MIT license). Images: `postgres:18.7-alpine3.25`, `haggardj2/karaokedock:4.2.2` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a screen with lyric lines and a microphone). It is not the KaraokeDock logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: KaraokeDock, MIT license, source code at https://github.com/haggardj2/KaraokeDock.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18244` | Web UI access (container port mapped to host port 18244) |
| File System: `DockerAppData/plainkit-karaokedock/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-karaokedock/`:

- `karaoke -> /media/karaoke (your karaoke tracks: MP4, CDG with MP3, ZIP)`
- `breakmusic -> /media/breakmusic (break music, read only for the app)`
- `playlists -> /media/playlists (saved break playlists as M3U files)`
- `downloads -> /media/downloads (YouTube copies downloaded with yt-dlp)`
- `images -> /media/images (uploaded Player backgrounds)`
- `snapshots -> /app/snapshots (encrypted database snapshots and their key)`
- `config -> /config (login.txt with the sign-in)`
- `secrets -> /secrets (the database password, made on the first start)`
- `db -> /var/lib/postgresql (the PostgreSQL database)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
KaraokeDock keeps in its PostgreSQL database (db/): the songs found in your folders, singers' names and optional profile pictures, the queue, rotation and song history, the host and admin accounts (passwords as bcrypt hashes), sign-in sessions and the settings, including any KaraFun, Google, Facebook or SSO keys you enter. Uploaded Player backgrounds are in images/, encrypted database snapshots with their key in snapshots/, login.txt with the sign-in in plain text in config/ (600) and the database password in secrets/ (600). The pages load the Inter and Material Symbols fonts from Google Fonts (fonts.googleapis.com, fonts.gstatic.com) and the Player loads the YouTube player from youtube.com. With online search on (the default) the app sends the search text to karaokenerds.com, for YouTube songs it reads the video page on youtube.com and, with downloads on (the default), downloads the video with yt-dlp. KaraFun, Google, Facebook and SSO are contacted only when you set them up. In the test the containers made no other connections.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-host](screenshots/01-host.png)
![02-player](screenshots/02-player.png)
![03-request-phone](screenshots/03-request-phone.png)
![04-libraries](screenshots/04-libraries.png)
![05-admin](screenshots/05-admin.png)
![06-signin](screenshots/06-signin.png)
