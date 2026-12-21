# FolderHost for TerraMaster TOS 7

Docker app package of [FolderHost](https://github.com/MertJSX/folderhost) for the TOS 7 App Center.
Upstream project: https://github.com/MertJSX/folderhost (GPL-3.0 license). Images: `mertjsx/folderhost:v26.11.0`, `alpine:3.25.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a folder with code brackets). It is not a FolderHost logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: folderhost, GPL-3.0 license, source code at https://github.com/MertJSX/folderhost.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18217` | Web UI access (container port mapped to host port 18217) |
| File System: `DockerAppData/plainkit-folderhost/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-folderhost/`:

- `data -> /data (host: the files, recovery_bin: deleted files, database.db: users, shares and audit log, config.yml and services.yml: settings, tmp: uploads in progress, .plainkit: marker of the last applied login file)`
- `login -> /login (admin-password.txt with the admin name and password)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
FolderHost keeps the files in data/host and deleted files in data/recovery_bin. data/database.db holds the users (password hashes, permissions, folder limits), share links, recovery records and the audit log, which records sign-ins with the client address and browser, and file actions. The audit log is cleared after 7 days (clear_logs_after in config.yml). data/config.yml holds the settings with the admin password and the key that signs sign-in tokens, owner-only, and login/ the admin name and password. The web pages load the JetBrains Mono font stylesheet from fonts.googleapis.com, and the code editor loads the Monaco editor from cdn.jsdelivr.net (both by upstream's web interface). The daily update check to api.folderhost.org is pointed at the container itself, so FolderHost makes no outbound connections (checked).
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-explorer](screenshots/01-explorer.png)
![02-code-editor](screenshots/02-code-editor.png)
![03-photo-preview](screenshots/03-photo-preview.png)
![04-users](screenshots/04-users.png)
![05-audit-log](screenshots/05-audit-log.png)
![06-signin](screenshots/06-signin.png)
