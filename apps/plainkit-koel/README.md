# Koel for TerraMaster TOS 7

Docker app package of [Koel](https://github.com/koel/koel) for the TOS 7 App Center.
Upstream project: https://github.com/koel/koel (MIT license). Images: `phanan/koel:10.0.0`, `postgres:16.16-alpine3.25` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon is the upstream Koel logo (docs/public/logo.svg), unchanged and centred on a dark rounded square.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Koel, MIT license, source code at https://github.com/koel/koel.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18099` | Web UI access (container port mapped to host port 18099) |
| File System: `DockerAppData/plainkit-koel/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-koel/`:

- `music -> /music (your music files; songs uploaded in the browser are saved here too)`
- `db -> /var/lib/postgresql/data (PostgreSQL database with accounts, library, playlists and play counts)`
- `storage -> /var/www/html/storage (Koel's working files: cache and compiled views, copied from the image on first start)`
- `images -> /var/www/html/storage/app/public/images (album covers and artist images)`
- `search-indexes -> /var/www/html/storage/search-indexes (search index)`
- `secrets -> /secrets (database password and app key, generated on first start)`
- `login -> /login (admin-password.txt, generated on first start)`

No files are written outside the application data root.

## Screenshots

![01-login](screenshots/01-login.png)
![02-library-scanned](screenshots/02-library-scanned.png)
![03-users](screenshots/03-users.png)
![04-all-songs-playing](screenshots/04-all-songs-playing.png)
![05-upload](screenshots/05-upload.png)
![06-member-playlist](screenshots/06-member-playlist.png)
![07-albums](screenshots/07-albums.png)
![08-after-reinstall](screenshots/08-after-reinstall.png)
