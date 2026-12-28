# duplistatus for TerraMaster TOS 7

Docker app package of [duplistatus](https://github.com/wsj-br/duplistatus) for the TOS 7 App Center.
Upstream project: https://github.com/wsj-br/duplistatus (Apache-2.0 license). Images: `wsjbr/duplistatus:1.6.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (three status rows with a clock). It is not the duplistatus or Duplicati logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: duplistatus, Apache-2.0 license, source code at https://github.com/wsj-br/duplistatus.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18254` | Web UI access (container port mapped to host port 18254) |
| File System: `DockerAppData/plainkit-duplistatus/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-duplistatus/`:

- `data -> database (backup reports, users, settings, audit log), encryption key and application logs`
- `login -> admin-password.txt with the first admin password, and the reset-admin-password marker`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
duplistatus keeps everything in data/ (mode 600 for uid 1000): the SQLite database with the backup reports your Duplicati servers send (server names, backup names, sizes, counts, messages), users with bcrypt password hashes, settings, the audit log and the application log. The first admin password is in login/admin-password.txt. Nothing is sent by default: ntfy has no server set (the public ntfy.sh is not used until you enter a server), email is off until you enter SMTP settings, no telemetry (NEXT_TELEMETRY_DISABLED is set in the image). The only automatic outside request is a read of the Duplicati release list from api.github.com (no data sent) at start and daily at 03:00 UTC, which can be changed in Settings, Duplicati Versions. The browser loads nothing from outside.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-dashboard](screenshots/01-dashboard.png)
![02-backup](screenshots/02-backup.png)
![03-settings](screenshots/03-settings.png)
![04-ntfy](screenshots/04-ntfy.png)
![05-versions](screenshots/05-versions.png)
![06-phone](screenshots/06-phone.png)
