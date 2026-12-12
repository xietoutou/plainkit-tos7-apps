# Backdrop CMS for TerraMaster TOS 7

Docker app package of [Backdrop CMS](https://github.com/backdrop/backdrop) for the TOS 7 App Center.
Upstream project: https://github.com/backdrop/backdrop (GPL-2.0-or-later license). Images: `backdrop:1.34.2-apache`, `mariadb:11.8.10-noble`, `busybox:1.37.0-musl` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a web page with a header and three cards). It is not the Backdrop CMS logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Backdrop CMS, GPL-2.0-or-later license, source code at https://github.com/backdrop/backdrop.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18142` | Web UI access (container port mapped to host port 18142) |
| File System: `DockerAppData/plainkit-backdrop/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-backdrop/`:

- `db -> /var/lib/mysql (MariaDB database with content, users and settings)`
- `files -> /var/www/html/files (uploaded files, image styles, aggregated CSS and JS)`
- `config -> /config (the site configuration in JSON files, outside the web root)`
- `modules -> /var/www/html/modules (added modules)`
- `themes -> /var/www/html/themes (added themes)`
- `layouts -> /var/www/html/layouts (added layouts)`
- `secrets -> /secrets (database passwords and the hash salt, generated on the first start, owner-only)`
- `login -> /login (first password of admin, and the place for the reset-admin-password file)`

No files are written outside the application data root.

## Screenshots

![01-home](screenshots/01-home.png)
![02-post](screenshots/02-post.png)
![03-content](screenshots/03-content.png)
