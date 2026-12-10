# Pinchflat for TerraMaster TOS 7

Docker app package of [Pinchflat](https://github.com/kieraneglin/pinchflat) for the TOS 7 App Center.
Upstream project: https://github.com/kieraneglin/pinchflat (AGPL-3.0 license). Images: `keglin/pinchflat:v2025.6.6` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon is the upstream project's logo, redrawn as SVG (upstream only ships PNG).

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Pinchflat, AGPL-3.0 license, source code at https://github.com/kieraneglin/pinchflat.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18945` | Web UI access (container port mapped to host port 18945) |
| File System: `DockerAppData/plainkit-pinchflat/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-pinchflat/`:

- `config -> /config (database, settings, logs and yt-dlp extras)`
- `downloads -> /downloads (downloaded videos, audio and metadata)`

No files are written outside the application data root.

## Screenshots

![01-home](screenshots/01-home.png)
![02-sources](screenshots/02-sources.png)
![03-source](screenshots/03-source.png)
![04-media-profile](screenshots/04-media-profile.png)
