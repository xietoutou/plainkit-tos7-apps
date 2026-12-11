# farmOS for TerraMaster TOS 7

Docker app package of [farmOS](https://github.com/farmOS/farmOS) for the TOS 7 App Center.
Upstream project: https://github.com/farmOS/farmOS (GPL-2.0-or-later license). Images: `farmos/farmos:3.5.13`, `postgres:16.16-alpine3.25`, `alpine:3.25.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon is drawn for this package (a sprout over field rows) and is not the farmOS logo: the farmOS trademark guidelines do not allow changing the logo, and the App Center needs a vector icon. farmOS is a registered trademark of Michael Stenta. This package is not affiliated with or endorsed by the farmOS project.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: farmOS, GPL-2.0-or-later license, source code at https://github.com/farmOS/farmOS.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18115` | Web UI access (container port mapped to host port 18115) |
| File System: `DockerAppData/plainkit-farmos/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-farmos/`:

- `db -> /var/lib/postgresql/data (PostgreSQL database)`
- `sites -> /opt/drupal/web/sites (settings.php with the database password, public files such as CSS and JS aggregates)`
- `private -> /opt/drupal/private (private files: photos and files attached to records, image styles, config sync folder)`
- `keys -> /opt/drupal/keys (OAuth2 key pair for the API, generated at install)`
- `secrets -> /secrets (database password, generated on first start)`
- `login -> /login (password of the first administrator, generated on first start)`

No files are written outside the application data root.

## Screenshots

![01-login](screenshots/01-login.png)
![02-dashboard](screenshots/02-dashboard.png)
![03-land](screenshots/03-land.png)
![04-harvest](screenshots/04-harvest.png)
![05-people](screenshots/05-people.png)
