# Chaptarr for TerraMaster TOS 7

Docker app package of [Chaptarr](https://github.com/Chaptarr/chaptarr) for the TOS 7 App Center.
Upstream project: https://github.com/Chaptarr/chaptarr (GPL-3.0 license). Images: `chaptarr/chaptarr:0.9.1000` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a book with a bookmark and a play button). It is not the Chaptarr logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Chaptarr, GPL-3.0 license, source code at https://github.com/Chaptarr/chaptarr.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18243` | Web UI access (container port mapped to host port 18243) |
| File System: `DockerAppData/plainkit-chaptarr/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-chaptarr/`:

- `config -> /config (database, settings, API key, cover cache, logs, backups, login.txt with the sign-in)`
- `data -> /data (your library: audiobooks/ and ebooks/, and downloads the app should import)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Chaptarr keeps in config/: its database (chaptarr.db) with the authors and books you follow, their editions, your files, the download history, the sign-in user (password as a salted PBKDF2 hash) and the settings of the indexers, download clients and other connections you add, including their keys and passwords, config.xml (600) with the API key, cached book covers (MediaCover), logs and backups, and login.txt with the sign-in in plain text. Upstream states it has no analytics or crash reporting. It contacts api2.chaptarr.com for book metadata and matching (search text, provider IDs, media type, tags and the file names being matched, per upstream not full paths or credentials) and for update checks (version, OS, architecture), and downloads covers from the addresses the metadata gives. Indexers, download clients, Hardcover, Audiobookshelf and other services are contacted only when you add them.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-signin](screenshots/01-signin.png)
![02-quickstart](screenshots/02-quickstart.png)
![03-add-author](screenshots/03-add-author.png)
![04-authors](screenshots/04-authors.png)
![05-author](screenshots/05-author.png)
![06-settings](screenshots/06-settings.png)
![07-phone](screenshots/07-phone.png)
