# phpList for TerraMaster TOS 7

Docker app package of [phpList](https://github.com/phpList/phplist3) for the TOS 7 App Center.
Upstream project: https://github.com/phpList/phplist3 (AGPL-3.0 license). Images: `phplist/phplist:3.7.0`, `mariadb:11.8.10-noble`, `busybox:1.37.0-musl` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (an envelope with a paper plane). It is not the phpList logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: phpList, AGPL-3.0 license, source code at https://github.com/phpList/phplist3.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18140` | Web UI access (container port mapped to host port 18140) |
| File System: `DockerAppData/plainkit-phplist/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-phplist/`:

- `db -> /var/lib/mysql (MariaDB database with lists, subscribers, campaigns, statistics and settings)`
- `config -> /config (settings.php, the mail server and other settings edited by the user)`
- `attachments -> /attachments (campaign attachments)`
- `images -> /var/www/phpList3/public_html/images (uploaded images)`
- `secrets -> /secrets (database passwords and the phpList secret, generated on the first start, owner-only)`
- `login -> /login (first password of admin, and the place for the reset-admin-password file)`

No files are written outside the application data root.

## Screenshots

![01-dashboard](screenshots/01-dashboard.png)
![02-campaigns](screenshots/02-campaigns.png)
![03-subscribe](screenshots/03-subscribe.png)
