# youtube-dl-nas for TerraMaster TOS 7

Docker app package of [youtube-dl-nas](https://github.com/hyeonsangjeon/youtube-dl-nas) for the TOS 7 App Center.
Upstream project: https://github.com/hyeonsangjeon/youtube-dl-nas (MIT license). Images: `modenaf360/youtube-dl-nas:26.1105` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a play button above a download arrow and a NAS). It is not the youtube-dl-nas logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: youtube-dl-nas, MIT license, source code at https://github.com/hyeonsangjeon/youtube-dl-nas.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18134` | Web UI access (container port mapped to host port 18134) |
| File System: `DockerAppData/plainkit-youtubedlnas/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-youtubedlnas/`:

- `downloads -> /downfolder (downloaded videos, audio and subtitles; files copied here also show in the library)`
- `state -> /usr/src/app/metadata (download history, queue, collections, AI connections with hashed tokens, the session key and the accepted terms)`
- `login -> /login (admin-password.txt with the sign-in ID and password, created with a random password on the first start; edit it and restart to change them)`

No files are written outside the application data root.

## Screenshots

![01-downloads](screenshots/01-downloads.png)
![02-library](screenshots/02-library.png)
![03-ai-connect](screenshots/03-ai-connect.png)
