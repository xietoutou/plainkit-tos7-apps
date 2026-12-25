# dmOffice for TerraMaster TOS 7

Docker app package of [dmOffice](https://github.com/Taloan/dmOffice) for the TOS 7 App Center.
Upstream project: https://github.com/Taloan/dmOffice (AGPL-3.0 license). Images: `taloan/dmoffice:2.3.2` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (an envelope and a calendar page). It is not the dmOffice logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: dmOffice, AGPL-3.0 license, source code at https://github.com/Taloan/dmOffice.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18250` | Web UI access (container port mapped to host port 18250) |
| File System: `DockerAppData/plainkit-dmoffice/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-dmoffice/`:

- `data -> /data (users.json, the encrypted user databases, blobs/, backups)`
- `config -> /config (master-key.txt and login.txt)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
dmOffice keeps everything in data/: users.json (logins, PBKDF2 password hashes, the wrapped keys of the user databases, two-step secrets), one encrypted database per user (copies of your mail, calendars, contacts, tasks, notes, mail account passwords, hashed app passwords, the names of your files), blobs/ (file contents and attachments, encrypted), and shared databases for chat, albums, security events and push. The keys are wrapped with the master key in config/master-key.txt (600), which is not in data/. config/login.txt holds the first password in plain text (600). There is no telemetry. The server connects to the mail servers you add, and otherwise only when you use a feature: weather and place search (open-meteo.com), place names in the journal (nominatim.openstreetmap.org), mail account auto setup (autoconfig.thunderbird.net, the domain's own autoconfig, cloudflare-dns.com for MX records), news feeds and calendar subscriptions you add, recipe search (duckduckgo.com), Microsoft sign-in for Outlook.com accounts, AbuseIPDB, S3 or WebDAV backup targets and AI providers only with your own keys. Each new sign-in sends a notice from your mail account to yourself. In the test the container made no outgoing connections while idle.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-mail](screenshots/01-mail.png)
![02-calendar](screenshots/02-calendar.png)
![03-overview](screenshots/03-overview.png)
![04-files](screenshots/04-files.png)
![05-contacts](screenshots/05-contacts.png)
![06-users](screenshots/06-users.png)
![07-phone](screenshots/07-phone.png)
