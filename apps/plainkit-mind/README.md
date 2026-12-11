# MIND for TerraMaster TOS 7

Docker app package of [MIND](https://github.com/Casvt/MIND) for the TOS 7 App Center.
Upstream project: https://github.com/Casvt/MIND (GPL-3.0 license). Images: `mrcas/mind:v1.5.4`, `alpine:3.25.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon is the upstream MIND favicon (frontend/static/img/favicon.svg): the same four circles and colours with the M as plain text, on a dark rounded square matching the app's theme.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: MIND, GPL-3.0 license, source code at https://github.com/Casvt/MIND.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18095` | Web UI access (container port mapped to host port 18095) |
| File System: `DockerAppData/plainkit-mind/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-mind/`:

- `db -> /app/db (MIND.db with users, reminders, templates and notification services, plus automatic database backups)`
- `logs -> /app/logs (MIND.log)`
- `login -> /login (admin-password.txt, generated on first start; read-only for the app)`

No files are written outside the application data root.

## Screenshots

![01-login](screenshots/01-login.png)
![02-admin-panel](screenshots/02-admin-panel.png)
![03-reminders](screenshots/03-reminders.png)
![04-notification-services](screenshots/04-notification-services.png)
![05-after-fired](screenshots/05-after-fired.png)
![06-after-reinstall](screenshots/06-after-reinstall.png)
