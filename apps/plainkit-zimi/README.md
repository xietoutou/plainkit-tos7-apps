# Zimi for TerraMaster TOS 7

Docker app package of [Zimi](https://github.com/epheterson/Zimi) for the TOS 7 App Center.
Upstream project: https://github.com/epheterson/Zimi (GPL-3.0 license). Images: `epheterson/zimi:1.16.4` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (an open book with a search lens). It is not the Zimi or Kiwix logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Zimi, GPL-3.0 license, source code at https://github.com/epheterson/Zimi.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18253` | Web UI access (container port mapped to host port 18253) |
| File System: `DockerAppData/plainkit-zimi/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-zimi/`:

- `config -> admin password, accounts, bookmarks, download state and search indexes`
- `zims -> the ZIM files (put your own .zim files here)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Zimi keeps its state in config/: the admin password hash (600), the first password in admin-password.txt until you delete it, user accounts, bookmarks and history of signed-in users, download state and search indexes. The ZIM files are in zims/. Nothing is sent anywhere by itself: no telemetry, the app update check is off and BitTorrent is off. When an admin opens the library manager, Zimi asks the Kiwix catalog (library.kiwix.org) for ZIM updates, and downloads come over HTTPS from the Kiwix mirrors. Optional extras (the capture browser, voices, OCR, satellite data, Almanac HD) are fetched only when an admin asks, and a capture of a web page fetches that page. Articles are served from the ZIM files, so reading makes no outside requests. In the test the container made no outgoing connections while nobody used the library manager.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-home](screenshots/01-home.png)
![02-search](screenshots/02-search.png)
![03-article](screenshots/03-article.png)
![04-catalog](screenshots/04-catalog.png)
![05-library](screenshots/05-library.png)
![06-phone](screenshots/06-phone.png)
