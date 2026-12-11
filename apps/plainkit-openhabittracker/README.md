# OpenHabitTracker for TerraMaster TOS 7

Docker app package of [OpenHabitTracker](https://github.com/Jinjinov/OpenHabitTracker) for the TOS 7 App Center.
Upstream project: https://github.com/Jinjinov/OpenHabitTracker (GPL-3.0 license). Images: `jinjinov/openhabittracker:1.2.7`, `alpine:3.25.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon is the upstream OpenHabitTracker icon (net.openhabittracker.OpenHabitTracker.svg) unchanged except for rounded corners on the background square.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: OpenHabitTracker, GPL-3.0 license, source code at https://github.com/Jinjinov/OpenHabitTracker.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18096` | Web UI access (container port mapped to host port 18096) |
| File System: `DockerAppData/plainkit-openhabittracker/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-openhabittracker/`:

- `data -> /app/.OpenHabitTracker (OpenHT.db with accounts, habits, tasks and notes; ASP.NET data-protection keys; watchdog/ request logs of the built-in log viewer)`
- `secrets -> /secrets (jwt_secret, generated on first start; read-only for the app)`
- `login -> /login (admin-password.txt, generated on first start; read-only for the app)`

No files are written outside the application data root.

## Screenshots

![01-login](screenshots/01-login.png)
![02-habits](screenshots/02-habits.png)
![03-account](screenshots/03-account.png)
![04-family-habits](screenshots/04-family-habits.png)
![05-family-tasks](screenshots/05-family-tasks.png)
![06-after-reinstall](screenshots/06-after-reinstall.png)
