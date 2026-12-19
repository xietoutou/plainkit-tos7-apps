# ChurchCRM for TerraMaster TOS 7

Docker app package of [ChurchCRM](https://github.com/ChurchCRM/CRM) for the TOS 7 App Center.
Upstream project: https://github.com/ChurchCRM/CRM (MIT license). Images: `churchcrm/crm:7.9.0-php8-apache`, `mariadb:11.8.10-noble`, `busybox:1.37.0-musl` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a small church with two people in front of it). It is not the ChurchCRM logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: ChurchCRM, MIT license, source code at https://github.com/ChurchCRM/CRM.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18201` | Web UI access (container port mapped to host port 18201) |
| File System: `DockerAppData/plainkit-churchcrm/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-churchcrm/`:

- `db -> /var/lib/mysql (MariaDB database with families, people, groups, events, giving, users and settings)`
- `include -> /var/www/html/Include (the Include folder of the program, copied from the image, with Config.php, the system ID and caches written by the app)`
- `images -> /var/www/html/Images (photos of people and families, the church logo and signature images, with the image's own files)`
- `logs -> /var/www/html/logs (the app's logs: sign-ins, errors)`
- `plugins -> /var/www/html/plugins/community (community plugins you install)`
- `data -> /var/lib/churchcrm (church logo and letterhead files, receipts, the marker of the last password set from the login file)`
- `secrets -> /secrets (database passwords, generated on the first start, owner-only)`
- `login -> /login (admin-password.txt with the Admin user name and password)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
ChurchCRM keeps its MariaDB database on the NAS: families and people with names, addresses, phone numbers, e-mail addresses, birthdays, classifications, notes and group memberships, events and attendance, donations, pledges and deposits, volunteer schedules, users with bcrypt password hashes and two-factor secrets, and the settings. Photos, the church logo and signature images are files in images, the app's own logs (sign-ins with user name and IP address, errors) are in logs. secrets holds the two database passwords, include holds Config.php with the database password (owner-only), login holds the Admin user name and password. The usage and error reports the app sends to PostHog are turned off (CHURCHCRM_DISABLE_POSTHOG_TELEMETRY). E-mail is off until an SMTP server is entered. Connections to other sites: map tiles from tile.openstreetmap.org (family pages and the map), address look-ups for addresses without coordinates through OpenStreetMap Nominatim (the address is sent, the geocoder can be changed in Admin > Settings), and the app reads release information and its community feedback list from GitHub. Other connections are made only for features you use, such as plugins.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![02-dashboard](screenshots/02-dashboard.png)
![04-family](screenshots/04-family.png)
![05-person](screenshots/05-person.png)
![06-group](screenshots/06-group.png)
![07-calendar](screenshots/07-calendar.png)
![08-settings](screenshots/08-settings.png)
