# 24seven for TerraMaster TOS 7

Docker app package of [24seven](https://github.com/Richy1989/24seven) for the TOS 7 App Center.
Upstream project: https://github.com/Richy1989/24seven (MIT license). Images: `richy1989/24seven:0.5.7` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a calendar page with a clock). It is not the 24seven logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: 24seven, MIT license, source code at https://github.com/Richy1989/24seven.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18247` | Web UI access (container port mapped to host port 18247) |
| File System: `DockerAppData/plainkit-24seven/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-24seven/`:

- `data -> /data (calendarit.db, dataprotection-keys/, jwt-signing.key, vapid.json)`
- `config -> /config (login.txt with the first account, address.txt with the optional site address)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
24seven keeps in data/: calendarit.db (SQLite: accounts with hashed passwords, calendars, appointments with guests and reminders, tasks, subscriptions, categories, contacts with their pictures, mail account settings and the outgoing mail queue), dataprotection-keys/ (the keys that decrypt the mailbox passwords stored in the database), jwt-signing.key (signs sign-in tokens) and vapid.json (keys for browser notifications). config/login.txt holds the first password in plain text (600). The server has no telemetry. It only connects out when you set it up: to your mail servers (SMTP and IMAP), to the .ics feeds you subscribe to and, for browser notifications, to the push service of each browser. The web page loads nothing from other sites. In the test the container made no outgoing connections.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-month](screenshots/01-month.png)
![02-week-tasks](screenshots/02-week-tasks.png)
![03-new-appointment](screenshots/03-new-appointment.png)
![04-contacts](screenshots/04-contacts.png)
![05-sync](screenshots/05-sync.png)
![06-users](screenshots/06-users.png)
![07-phone](screenshots/07-phone.png)
