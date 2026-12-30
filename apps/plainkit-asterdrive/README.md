# AsterDrive for TerraMaster TOS 7

Docker app package of [AsterDrive](https://github.com/AsterCommunity/AsterDrive) for the TOS 7 App Center.
Upstream project: https://github.com/AsterCommunity/AsterDrive (MIT OR Apache-2.0 license). Images: `e1saps/asterdrive:v0.7.4`, `keinos/sqlite3:3.54.1` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a folder with a star). It is not the AsterDrive logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: AsterDrive, MIT OR Apache-2.0 license, source code at https://github.com/AsterCommunity/AsterDrive.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18257` | Web UI access (container port mapped to host port 18257) |
| File System: `DockerAppData/plainkit-asterdrive/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-asterdrive/`:

- `data -> database (users, folders, file names, versions, shares, settings, audit log), config.toml with the generated secrets, and the uploaded files in data/uploads`
- `login -> admin-password.txt with the admin password, and the reset-admin-password marker`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
AsterDrive keeps everything in data/ (mode 600 for uid 1000): the SQLite database with users (Argon2id password hashes), folders, file names, versions, shares, WebDAV accounts, settings and the audit log, config.toml with the secrets generated at the first start, and the uploaded files in data/uploads under random names. The first admin password is in login/admin-password.txt. Nothing is sent by default: no telemetry, no update check, email is off until you enter SMTP settings. Outside services are only used on a user's action: Gravatar (www.gravatar.com, sends a hash of the email address) when a user picks a Gravatar avatar, and the Microsoft (view.officeapps.live.com) and Google (docs.google.com) Office viewers, which receive a short-lived link to the file, when a user opens a document with them from Open With. Link import downloads only the addresses a user enters. The browser loads nothing from outside.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-sign-in](screenshots/01-sign-in.png)
![02-files](screenshots/02-files.png)
![03-photos](screenshots/03-photos.png)
![04-preview](screenshots/04-preview.png)
![05-share](screenshots/05-share.png)
![06-share-public](screenshots/06-share-public.png)
![07-admin](screenshots/07-admin.png)
![08-storage](screenshots/08-storage.png)
![09-webdav](screenshots/09-webdav.png)
![10-files-zh](screenshots/10-files-zh.png)
![11-phone](screenshots/11-phone.png)
