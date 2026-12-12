# Ampache for TerraMaster TOS 7

Docker app package of [Ampache](https://github.com/ampache/ampache) for the TOS 7 App Center.
Upstream project: https://github.com/ampache/ampache (AGPL-3.0 license). Images: `ampache/ampache:nosql8.5.0`, `mariadb:11.8.10-noble`, `busybox:1.37.0-musl` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a vinyl record with a sound wave). It is not the Ampache logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Ampache, AGPL-3.0 license, source code at https://github.com/ampache/ampache.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18146` | Web UI access (container port mapped to host port 18146) |
| File System: `DockerAppData/plainkit-ampache/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-ampache/`:

- `config -> /var/www/config (ampache.cfg.php with the database connection and secret key, and the default config files)`
- `music -> /media (your music files, scanned by the catalog named music)`
- `db -> /var/lib/mysql (MariaDB database with users, the music library, playlists and statistics)`
- `secrets -> /secrets (database passwords, generated on the first start)`
- `login -> /login (first password of admin, and the place for the reset-admin-password file)`

No files are written outside the application data root.

## Screenshots

![01-player](screenshots/01-player.png)
![02-albums](screenshots/02-albums.png)
![03-catalogs](screenshots/03-catalogs.png)
