# easyReader for TerraMaster TOS 7

Docker app package of [easyReader](https://github.com/zmfy/easy-Reader) for the TOS 7 App Center.
Upstream project: https://github.com/zmfy/easy-Reader (MIT license). Images: `dls7788/easy-reader:1.11.6` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (an open book with a bookmark). It is not the easyReader logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: easyReader, MIT license, source code at https://github.com/zmfy/easy-Reader.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18237` | Web UI access (container port mapped to host port 18237) |
| File System: `DockerAppData/plainkit-easyreader/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-easyreader/`:

- `data -> /app/data (database, covers, session key, certificates)`
- `books -> /app/books (put your TXT, EPUB, PDF and UMD files here)`
- `login -> /login (login.txt with the admin user name and password)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
easyReader keeps the books where you put them (books/) and in data/ the SQLite database (users with bcrypt password hashes, books, reading progress, bookmarks, settings and AI keys you enter), the covers, the session key (.jwt_secret) and HTTPS certificates you upload. login/ holds the first admin password. The update check and the anonymous usage statistics (both to easyreader.ucool.uk) are turned off in this package, and the page does not load web fonts from fonts.googleapis.com. The app then contacts no other host. AI services, SMTP mail for invites and external OPDS catalogs are contacted only after an admin sets them up. The help and feedback links in the user menu are plain links, opened only when clicked. Book covers (images only) can be opened without signing in by whoever knows their address.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-library](screenshots/01-library.png)
![02-book](screenshots/02-book.png)
![03-reader](screenshots/03-reader.png)
![04-contents](screenshots/04-contents.png)
![05-night](screenshots/05-night.png)
![06-users](screenshots/06-users.png)
![07-phone](screenshots/07-phone.png)
