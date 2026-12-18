# RSSBox for TerraMaster TOS 7

Docker app package of [RSSBox](https://github.com/versun/rssbox) for the TOS 7 App Center.
Upstream project: https://github.com/versun/rssbox (GPL-3.0 license). Images: `versun/rssbox:2026.12.11` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a box with a feed symbol). It is not the RSSBox logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: RSSBox, GPL-3.0 license, source code at https://github.com/versun/rssbox.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18182` | Web UI access (container port mapped to host port 18182) |
| File System: `DockerAppData/plainkit-rssbox/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-rssbox/`:

- `data -> /app/data (SQLite database with feeds, entries, translations, engines and the account, the cache, app.log and secrets/ with the keys, keep them together)`
- `config -> /config (settings.env: time zone, default language, log level and feed User-Agent)`
- `login -> /login (admin-password.txt, the sign-in of the administrator)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
RSSBox keeps its data on the NAS in data: feeds, entries and their translations, translation engines with their API keys (encrypted with the key in data/secrets), settings and the administrator account in an SQLite database, plus the cache and app.log. The web pages load nothing from other sites, except when the update icon at the bottom of the page is clicked, which asks api.github.com for the latest release. RSSBox downloads the feeds you add (and the full articles if Fetch Original Article is on) from their websites, and sends the titles and content to be translated, summarized or filtered to the translation engines you set up (for example OpenAI or another OpenAI-compatible API, DeepL or a LibreTranslate server). Those services receive that text and may charge for it under their own terms. Nothing else is sent. The translated feeds are served without sign-in at their links on the NAS.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-sign-in](screenshots/01-sign-in.png)
![02-feeds](screenshots/02-feeds.png)
![03-translation-settings](screenshots/03-translation-settings.png)
![04-translated-feed](screenshots/04-translated-feed.png)
