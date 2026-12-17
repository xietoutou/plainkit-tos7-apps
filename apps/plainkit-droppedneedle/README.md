# DroppedNeedle for TerraMaster TOS 7

Docker app package of [DroppedNeedle](https://github.com/DroppedNeedle/DroppedNeedle) for the TOS 7 App Center.
Upstream project: https://github.com/DroppedNeedle/DroppedNeedle (AGPL-3.0 license). Images: `droppedneedle/droppedneedle:v3.4.0`, `busybox:1.37.0-musl` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a record with a tonearm and a download arrow). It is not the DroppedNeedle logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: DroppedNeedle, AGPL-3.0 license, source code at https://github.com/DroppedNeedle/DroppedNeedle.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18165` | Web UI access (container port mapped to host port 18165) |
| File System: `DockerAppData/plainkit-droppedneedle/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-droppedneedle/`:

- `config -> /app/config (database with settings, users, library index and requests, data_enc.key, timezone)`
- `cache -> /app/cache (artwork and lookup cache, temporary files)`
- `plugins -> /app/plugins (plugins you add)`
- `imports -> /app/imports (drop imports waiting to be filed)`
- `media -> /data (music: the library, downloads: completed downloads of your download clients)`
- `login -> /login (admin-password.txt, the first password of the admin account)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
DroppedNeedle keeps its database, settings, user accounts and the key that encrypts stored service passwords in the config folder on the NAS, and sends no usage data. With the default settings it contacts these outside services: BrainzMash (api.brainzmash.cc, the default MusicBrainz mirror) for artist, album and track data, Cover Art Archive, Deezer and Wikimedia for covers, artist pictures and biographies, Deezer for the popular albums shown on Home and Discover, ListenBrainz (listenbrainz.org) for recommendations, GitHub (api.github.com) for the update check and the changelog, and Have I Been Pwned (api.pwnedpasswords.com) when a password is set or changed (only the first 5 characters of its SHA-1 hash are sent). These requests carry the names and MusicBrainz IDs of the music you browse and a User-Agent with the upstream contact address. Other services are contacted only after you set them up in Settings: AcoustID, LRCLIB, Last.fm, Spotify, YouTube, Plex, Jellyfin, Navidrome, Discogs, iTunes, TheAudioDB, Open-Meteo, Skiddle, Ticketmaster, Newznab indexers or Prowlarr, and your own slskd, SABnzbd, NZBGet or Deemix.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-login](screenshots/01-login.png)
![02-library-settings](screenshots/02-library-settings.png)
![03-library](screenshots/03-library.png)
![04-albums](screenshots/04-albums.png)
![05-album-playing](screenshots/05-album-playing.png)
![06-download-clients](screenshots/06-download-clients.png)
![07-users](screenshots/07-users.png)
