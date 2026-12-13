# Black Candy for TerraMaster TOS 7

Docker app package of [Black Candy](https://github.com/blackcandy-org/blackcandy) for the TOS 7 App Center.
Upstream project: https://github.com/blackcandy-org/blackcandy (MIT license). Images: `blackcandy/blackcandy:3.2.2` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a vinyl record and a music note). It is not the Black Candy logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Black Candy, MIT license, source code at https://github.com/blackcandy-org/blackcandy.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18153` | Web UI access (container port mapped to host port 18153) |
| File System: `DockerAppData/plainkit-blackcandy/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-blackcandy/`:

- `storage -> /rails/storage (SQLite databases with users, the music library, playlists and settings, album covers, and the key that signs sign-ins)`
- `music -> /media (your music files, mounted read-only)`
- `login -> /login (e-mail and first password of the administrator, and the place for the reset-admin-password file)`

No files are written outside the application data root.

## Screenshots

![01-home](screenshots/01-home.png)
![02-album](screenshots/02-album.png)
![03-albums](screenshots/03-albums.png)
