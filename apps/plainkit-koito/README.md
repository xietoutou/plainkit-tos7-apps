# Koito for TerraMaster TOS 7

Docker app package of [Koito](https://github.com/gabehf/koito) for the TOS 7 App Center.
Upstream project: https://github.com/gabehf/koito (MIT license). Images: `gabehf/koito:v0.3.2` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a record next to a small bar chart). It is not the Koito logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Koito, MIT license, source code at https://github.com/gabehf/koito.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18168` | Web UI access (container port mapped to host port 18168) |
| File System: `DockerAppData/plainkit-koito/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-koito/`:

- `data -> /etc/koito (SQLite database with listens, users, sessions and API keys, image cache, and import/ for history exports to import)`
- `login -> /login (admin-password.txt, the first password of the admin account)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Koito keeps its SQLite database (listens, artists, albums, tracks, aliases, users, sessions and API keys) and its image cache on the NAS. It has no telemetry. With the default settings it contacts these outside services: MusicBrainz (musicbrainz.org) to look up artists, albums, track lengths and aliases for submitted and imported listens, and Deezer (api.deezer.com) and the Cover Art Archive (coverartarchive.org) to download artist pictures and album covers, which sends artist and album names or MusicBrainz IDs to them. These can be turned off with KOITO_DISABLE_MUSICBRAINZ, KOITO_DISABLE_DEEZER and KOITO_DISABLE_COVER_ART_ARCHIVE. Last.fm, a Subsonic server and relaying listens to another ListenBrainz server are used only after you set them up. The statistics pages can be viewed without signing in by anyone who can reach the port.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-home](screenshots/01-home.png)
![02-sign-in](screenshots/02-sign-in.png)
![03-artist](screenshots/03-artist.png)
![04-account](screenshots/04-account.png)
