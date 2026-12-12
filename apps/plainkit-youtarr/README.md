# Youtarr for TerraMaster TOS 7

Docker app package of [Youtarr](https://github.com/DialmasterOrg/Youtarr) for the TOS 7 App Center.
Upstream project: https://github.com/DialmasterOrg/Youtarr (ISC license). Images: `dialmaster/youtarr:v1.97.2`, `mariadb:11.8.10-noble`, `alpine:3.25.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a video frame with a download arrow). It is not the Youtarr logo and not a YouTube logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Youtarr, ISC license, source code at https://github.com/DialmasterOrg/Youtarr.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18120` | Web UI access (container port mapped to host port 18120) |
| File System: `DockerAppData/plainkit-youtarr/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-youtarr/`:

- `downloads -> /usr/src/app/data (downloaded videos, thumbnails and NFO files, one folder per channel)`
- `config -> /app/config (config.json with settings and the hashed password, logs, yt-dlp cache)`
- `db -> /var/lib/mysql (MariaDB database: channels, playlists, videos, jobs)`
- `jobs -> /app/jobs (download job state)`
- `images -> /app/server/images (channel and video thumbnails for the web UI)`
- `tools -> /tools (the yt-dlp copy that the app runs and updates)`
- `secrets -> /secrets (database passwords, generated on first start)`
- `login -> /login (first password of the account admin, generated on first start)`

No files are written outside the application data root.

## Screenshots

![01-videos](screenshots/01-videos.png)
![02-channels](screenshots/02-channels.png)
![03-manual-download](screenshots/03-manual-download.png)
![04-ytdlp-settings](screenshots/04-ytdlp-settings.png)
