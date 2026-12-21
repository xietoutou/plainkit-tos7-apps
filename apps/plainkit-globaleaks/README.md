# GlobaLeaks for TerraMaster TOS 7

Docker app package of [GlobaLeaks](https://github.com/globaleaks/globaleaks-whistleblowing-software) for the TOS 7 App Center.
Upstream project: https://github.com/globaleaks/globaleaks-whistleblowing-software (AGPL-3.0 license). Images: `globaleaks/globaleaks:v5.0.101` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a speech bubble with a padlock and a check mark). It is not the GlobaLeaks logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: GlobaLeaks, AGPL-3.0 license, source code at https://github.com/globaleaks/globaleaks-whistleblowing-software.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18227` | Web UI access (container port mapped to host port 18227) |
| File System: `DockerAppData/plainkit-globaleaks/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-globaleaks/`:

- `data -> /var/globaleaks (SQLite database, encrypted attachments, HTTPS and onion keys, logs)`
- `login -> /login (admin-password.txt with the names and first passwords of the two accounts)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
GlobaLeaks keeps its data in data/: the SQLite database (settings, users, questionnaires and the reports with their answers, messages and comments, encrypted for each recipient), the attachments (encrypted), the HTTPS and onion service keys and its logs. login/ holds admin-password.txt with the names and first passwords of the two accounts created at the first start. GlobaLeaks starts Tor, which connects to the Tor network, contacts deb.globaleaks.org to check for updates and to fetch the Tor exit node list, and sends e-mail notifications through the mail server set in Notifications (by default mail.globaleaks.org, run by the GlobaLeaks project) once a user adds an address and turns them on. Exception reports to the GlobaLeaks developers are off. The pages load nothing from other hosts.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-home](screenshots/01-home.png)
![02-report-form](screenshots/02-report-form.png)
![03-receipt](screenshots/03-receipt.png)
![04-reports](screenshots/04-reports.png)
![05-report](screenshots/05-report.png)
![06-users](screenshots/06-users.png)
![07-tor](screenshots/07-tor.png)
