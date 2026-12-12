# Chevereto for TerraMaster TOS 7

Docker app package of [Chevereto](https://github.com/chevereto/chevereto) for the TOS 7 App Center.
Upstream project: https://github.com/chevereto/chevereto (AGPL-3.0 license). Images: `chevereto/chevereto:4.5.9`, `mariadb:11.8.10-noble` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a picture with an upload arrow). It is not the Chevereto logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Chevereto, AGPL-3.0 license, source code at https://github.com/chevereto/chevereto.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18131` | Web UI access (container port mapped to host port 18131) |
| File System: `DockerAppData/plainkit-chevereto/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-chevereto/`:

- `images -> /var/www/html/images (uploaded files with their thumbnails and medium-size copies)`
- `content -> /var/www/html/content (logo, home cover, profile pictures, pages and the theme files, copied from the image on each start)`
- `app-content -> /var/www/html/app/content (install marker)`
- `db -> /var/lib/mysql (MariaDB database with users, albums, tags, settings and file records)`
- `secrets -> /secrets (database passwords, encryption key and the first password of admin, generated on first start, owner-only)`
- `login -> /login (first password of admin, and the place for the reset-admin-password file)`

No files are written outside the application data root.

## Screenshots

![01-album](screenshots/01-album.png)
![02-viewer](screenshots/02-viewer.png)
![03-upload-links](screenshots/03-upload-links.png)
![04-users](screenshots/04-users.png)
