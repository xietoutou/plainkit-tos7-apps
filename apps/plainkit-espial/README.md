# Espial for TerraMaster TOS 7

Docker app package of [Espial](https://github.com/jonschoning/espial) for the TOS 7 App Center.
Upstream project: https://github.com/jonschoning/espial (AGPL-3.0 license). Images: `jonschoning/espial:0.0.42`, `alpine:3.25.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a list page with a bookmark ribbon). It is not an Espial logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: espial, AGPL-3.0 license, source code at https://github.com/jonschoning/espial.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18215` | Web UI access (container port mapped to host port 18215) |
| File System: `DockerAppData/plainkit-espial/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-espial/`:

- `data -> /app/data (espial.sqlite3 with bookmarks, notes and accounts, .plainkit: marker of the last applied login file)`
- `secrets -> /secrets (session cookie key, generated on first start, owner-only)`
- `login -> /login (admin-password.txt with the account name and password)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Espial keeps its data in data/espial.sqlite3: bookmarks (URL, title, description, tags, private, read later, starred), notes, accounts (user name, password hash, hashed API key, settings). Public bookmarks and notes are shown on the account's page and RSS feed to anyone who can reach the NAS. secrets/ holds the key for the session cookies, login/ the account name and password. Request logging is off, so page visits and client addresses are not logged. The fetch button on the add page requests the bookmarked page to read its title. Archiving to the Wayback Machine or ArchiveBox is off. Otherwise Espial makes no outbound connections, and the pages load nothing from other hosts (checked).
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-bookmarks](screenshots/01-bookmarks.png)
![02-notes](screenshots/02-notes.png)
![03-settings](screenshots/03-settings.png)
![04-public-page](screenshots/04-public-page.png)
![05-signin](screenshots/05-signin.png)
