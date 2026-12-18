# Nowen Note for TerraMaster TOS 7

Docker app package of [Nowen Note](https://github.com/cropflre/nowen-note) for the TOS 7 App Center.
Upstream project: https://github.com/cropflre/nowen-note (GPL-3.0 license). Images: `cropflre/nowen-note:v1.6.5`, `nginxinc/nginx-unprivileged:1.31.7-alpine3.24` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a note page with a checklist and a pencil). It is not the Nowen Note logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Nowen Note, GPL-3.0 license, source code at https://github.com/cropflre/nowen-note.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18175` | Web UI access (container port mapped to host port 18175) |
| File System: `DockerAppData/plainkit-nowen-note/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-nowen-note/`:

- `data -> /app/data (nowen-note.db with accounts, notes, tasks and settings, attachments, backups, fonts and .jwt_secret, the sign-in key)`
- `login -> /login (admin-password.txt, the sign-in of the administrator)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Nowen Note keeps everything on the NAS: accounts, notes, tasks, records and settings in SQLite (data/nowen-note.db), attachments in data/attachments, automatic backups in data/backups and the sign-in key in data/.jwt_secret. Attachment links in notes are signed and expire. A note or space shared with a public link can be opened with it by anyone who can reach the NAS. Data goes out only for features you set up or open: the AI provider you add (your text is sent to it), WebDAV, email or S3 backup and storage targets you configure, videos embedded in a note (YouTube, Bilibili and others, loaded by your browser), the community plugin catalog (read by the NAS) and calendar holiday updates (read by your browser), both from raw.githubusercontent.com, and the version check when the About or download page is opened (the NAS asks api.github.com and github.com, no user data). On the LAN the app announces itself by mDNS so the desktop and mobile apps can find it. Nothing else is sent out.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-sign-in](screenshots/01-sign-in.png)
![02-note](screenshots/02-note.png)
![03-note-image](screenshots/03-note-image.png)
![04-tasks](screenshots/04-tasks.png)
