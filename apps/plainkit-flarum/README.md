# Flarum for TerraMaster TOS 7

Docker app package of [Flarum](https://github.com/flarum/flarum) for the TOS 7 App Center.
Upstream project: https://github.com/flarum/flarum (MIT license). Images: `crazymax/flarum:2.0.2`, `mariadb:11.8.10-noble` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (two speech bubbles). It is not the Flarum logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Flarum, MIT license, source code at https://github.com/flarum/flarum.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18154` | Web UI access (container port mapped to host port 18154) |
| File System: `DockerAppData/plainkit-flarum/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-flarum/`:

- `data -> /data (assets: uploaded avatars, logo and favicon and the compiled JavaScript and CSS, storage: sessions, cache, formatter and logs, extensions: the list of extra extensions and their download cache, base-url.txt: the optional fixed address)`
- `db -> /var/lib/mysql (MariaDB database with users, discussions, posts and settings)`
- `secrets -> /secrets (database passwords, generated on the first start)`
- `login -> /login (user name, e-mail and first password of the administrator, and the place for the reset-admin-password file)`

No files are written outside the application data root.

## Screenshots

![01-home](screenshots/01-home.png)
![02-discussion](screenshots/02-discussion.png)
![03-admin](screenshots/03-admin.png)
