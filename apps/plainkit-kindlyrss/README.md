# Kindly RSS Reader for TerraMaster TOS 7

Docker app package of [Kindly RSS Reader](https://github.com/nicoan/kindly-rss-reader) for the TOS 7 App Center.
Upstream project: https://github.com/nicoan/kindly-rss-reader (AGPL-3.0 license). Images: `nicoan/kindly-rss-reader:0.7.0`, `nginxinc/nginx-unprivileged:1.31.7-alpine3.24` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a page with a feed sign). It is not the Kindly RSS Reader logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Kindly RSS Reader, AGPL-3.0 license, source code at https://github.com/nicoan/kindly-rss-reader.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18258` | Web UI access (container port mapped to host port 18258) |
| File System: `DockerAppData/plainkit-kindlyrss/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-kindlyrss/`:

- `data -> database.db (feeds and articles), articles/ (article pages and pictures), favicons/ (site icons) and config.json (reading settings)`
- `config -> login.txt with the username and password of the sign-in`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Kindly RSS Reader keeps everything in data/ (mode 600 for uid 1000): database.db with the feeds and articles, articles/ with the article pages and their pictures, favicons/ with the site icons, and config.json with the reading settings. The sign-in is in config/login.txt. The NAS connects only to the feeds you add: the feed address, the article pages and pictures it links to, and the home page of the feed site for its icon, when a feed is added or opened more than two hours after the last check. There is no telemetry, no update check and no background polling. The browser loads nothing from outside: fonts, icons and the saved pictures come from the NAS. Links inside articles open the original site only when you follow them.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-feeds](screenshots/01-feeds.png)
![02-articles](screenshots/02-articles.png)
![03-article-picture](screenshots/03-article-picture.png)
![04-article](screenshots/04-article.png)
![05-add-feed](screenshots/05-add-feed.png)
![06-settings](screenshots/06-settings.png)
![07-dark](screenshots/07-dark.png)
![08-ereader](screenshots/08-ereader.png)
![09-phone](screenshots/09-phone.png)
