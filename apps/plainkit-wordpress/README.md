# WordPress for TerraMaster TOS 7

Docker app package of [WordPress](https://github.com/WordPress/WordPress) for the TOS 7 App Center.
Upstream project: https://github.com/WordPress/WordPress (GPL-2.0-or-later license). Images: `wordpress:7.2.0-php8.4-apache`, `mariadb:11.8.10-noble`, `alpine:3.25.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon is the upstream WordPress logo (wp-admin/images/wordpress-logo.svg) on a white disc with a little padding; shapes and colours unchanged.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: WordPress, GPL-2.0-or-later license, source code at https://github.com/WordPress/WordPress.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18094` | Web UI access (container port mapped to host port 18094) |
| File System: `DockerAppData/plainkit-wordpress/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-wordpress/`:

- `html -> /var/www/html (WordPress files copied on first start, wp-config.php with unique keys, plugins, themes and uploads in wp-content)`
- `db -> /var/lib/mysql (MariaDB database with posts, pages, users and settings)`
- `secrets -> /secrets (random database passwords, created on first start, owner-only)`

No files are written outside the application data root.

## Screenshots

![01-install](screenshots/01-install.png)
![02-dashboard](screenshots/02-dashboard.png)
![03-front-page](screenshots/03-front-page.png)
![04-post](screenshots/04-post.png)
![05-media](screenshots/05-media.png)
![06-plugins](screenshots/06-plugins.png)
![07-after-reinstall](screenshots/07-after-reinstall.png)
