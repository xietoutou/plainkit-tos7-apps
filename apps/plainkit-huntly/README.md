# Huntly for TerraMaster TOS 7

Docker app package of [Huntly](https://github.com/lcomplete/huntly) for the TOS 7 App Center.
Upstream project: https://github.com/lcomplete/huntly (Apache-2.0 license). Images: `lcomplete/huntly:0.6.6` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (an open book with a feed symbol and a highlighter stroke). It is not the Huntly logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Huntly, Apache-2.0 license, source code at https://github.com/lcomplete/huntly.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18231` | Web UI access (container port mapped to host port 18231) |
| File System: `DockerAppData/plainkit-huntly/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-huntly/`:

- `data -> /data (SQLite database, search index, Markdown exports, sign-in key)`
- `login -> /login (login.txt with the first user name and password)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Huntly keeps the account (bcrypt password hash), feeds, saved pages, highlights and settings (with the AI, GitHub and proxy keys you enter) in a SQLite database in data/, with a search index in data/lucene and Markdown exports in data/markdown_cache. data/.plainkit/jwt-secret is the key that signs the sign-in tokens, login/ holds the first user name and password. Huntly connects only to the feeds and pages you add (and to GitHub or an AI provider when you set them up). It has no update check or telemetry and the pages load nothing from other hosts.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-home](screenshots/01-home.png)
![02-feeds](screenshots/02-feeds.png)
![03-article](screenshots/03-article.png)
![04-library](screenshots/04-library.png)
![05-highlights](screenshots/05-highlights.png)
![06-search](screenshots/06-search.png)
![07-settings-feeds](screenshots/07-settings-feeds.png)
