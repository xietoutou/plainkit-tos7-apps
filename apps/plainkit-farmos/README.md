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

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
farmOS keeps its data on the NAS: the PostgreSQL database in db/ (assets, logs, quantities, users and their password hashes), the photos and files attached to records in private/, the site settings in sites/, the OAuth2 key pair for the API in keys/, and the generated passwords in secrets/ and login/ (mode 600, folders 700, uid 1000). Nothing is sent to PlainKit. Third-party services, all from upstream farmOS/Drupal: (1) map tiles from a.tile.openstreetmap.org, b. and c. (OpenStreetMap Foundation, UK, served through a worldwide CDN): the browser requests map images for the area shown, which sends your IP address and the map area. (2) cdn.jsdelivr.net (jsDelivr, worldwide CDN): on the Locations page the browser loads the lodash and inspire-tree scripts, which sends your IP address. (3) updates.drupal.org (Drupal Association, USA): once a day, when cron runs, the server asks for available updates and sends the Drupal and farmOS versions, the list of enabled modules and an anonymous site key. Upstream offers no setting to turn off the map tiles. The update check can be turned off by uninstalling the Update Manager module at /admin/modules/uninstall. Field Kit and other API clients only connect if you turn on an API consumer.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-login](screenshots/01-login.png)
![02-dashboard](screenshots/02-dashboard.png)
![03-land](screenshots/03-land.png)
![04-harvest](screenshots/04-harvest.png)
![05-people](screenshots/05-people.png)
