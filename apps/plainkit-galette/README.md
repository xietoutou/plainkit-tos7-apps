# Galette for TerraMaster TOS 7

Docker app package of [Galette](https://github.com/galette/galette) for the TOS 7 App Center.
Upstream project: https://github.com/galette/galette (GPL-3.0 license). Images: `galette/galette:1.3.3-20261214`, `mariadb:11.8.10-noble`, `busybox:1.37.0-musl` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a member card with a person and a check mark). It is not the Galette logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Galette, GPL-3.0 license, source code at https://github.com/galette/galette.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18193` | Web UI access (container port mapped to host port 18193) |
| File System: `DockerAppData/plainkit-galette/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-galette/`:

- `db -> /var/lib/mysql (MariaDB database)`
- `data -> /var/www/galette/data (member photos, documents, attachments, exports, imports, caches, logs, plugin data and .plainkit with the checksum of the applied credentials)`
- `config -> /var/www/galette/config (config.inc.php, written at every start, and the optional upstream configuration files)`
- `secrets -> /secrets (database passwords and the token for post contribution scripts, generated on the first start, owner-only)`
- `login -> /login (admin-password.txt, user and password of the super administrator)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Galette keeps members, contributions, transactions, groups, mailings, settings, the super administrator and the data of the plugins in a MariaDB database in db, member photos, documents, attachments, exports, imports, caches and its logs in data, the database passwords and the script token in secrets and the optional upstream configuration files in config. login holds the user and password of the super administrator. When staff or administrators open the dashboard, the server reads the Galette news feed from galette.eu (and the news feed of the association, if one is set in the settings). When pages are shown, it asks api.github.com for the latest releases of Galette and its plugins (the answers are cached for a while). The pages load nothing from other sites. Only when you use them: the Telemetry and Register buttons on the dashboard send information about the instance to telemetry.galette.eu, mails go to the mail server you set, the Maps plugin looks up the coordinates of towns at nominatim.openstreetmap.org and the browser loads map tiles from tile.openstreetmap.org or the tile provider you choose, and the PayPal plugin sends payers to paypal.com and receives its payment notices.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-sign-in](screenshots/01-sign-in.png)
![02-dashboard](screenshots/02-dashboard.png)
![03-members](screenshots/03-members.png)
![04-member](screenshots/04-member.png)
![05-contributions](screenshots/05-contributions.png)
![06-plugins](screenshots/06-plugins.png)
