# Joomla for TerraMaster TOS 7

Docker app package of [Joomla](https://github.com/joomla/joomla-cms) for the TOS 7 App Center.
Upstream project: https://github.com/joomla/joomla-cms (GPL-2.0-or-later license). Images: `joomla:6.2.2-php8.4-apache`, `mariadb:11.8.10-noble`, `alpine:3.25.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a web page with content blocks). It is not the Joomla! logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Joomla, GPL-2.0-or-later license, source code at https://github.com/joomla/joomla-cms.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18121` | Web UI access (container port mapped to host port 18121) |
| File System: `DockerAppData/plainkit-joomla/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-joomla/`:

- `html -> /var/www/html (Joomla files copied and installed on first start, configuration.php, images, extensions, templates and languages)`
- `db -> /var/lib/mysql (MariaDB database: articles, menus, users and settings)`
- `secrets -> /secrets (database passwords and the first administrator password, generated on first start, owner-only)`
- `login -> /login (first password of the administrator admin, and the place for the reset-admin-password file)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-site](screenshots/01-site.png)
![02-dashboard](screenshots/02-dashboard.png)
![03-article-editor](screenshots/03-article-editor.png)
![04-media](screenshots/04-media.png)
