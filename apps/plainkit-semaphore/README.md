# Semaphore UI for TerraMaster TOS 7

Docker app package of [Semaphore UI](https://github.com/semaphoreui/semaphore) for the TOS 7 App Center.
Upstream project: https://github.com/semaphoreui/semaphore (MIT license). Images: `semaphoreui/semaphore:v2.20.24` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon is the upstream Semaphore UI logo (favicon.svg from its web UI), rewritten as a plain SVG with the same four circles.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Semaphore UI, MIT license, source code at https://github.com/semaphoreui/semaphore.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `13000` | Web UI access (container port mapped to host port 13000) |
| File System: `DockerAppData/plainkit-semaphore/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-semaphore/`:

- `config -> /etc/semaphore (config.json with the cookie and access-key encryption keys, created on first start, owner-only)`
- `data -> /var/lib/semaphore (SQLite database with projects, keys, templates and task history)`
- `work -> /tmp/semaphore (Git checkouts and temporary files of running tasks)`
- `login -> /login (admin-password.txt: the first admin password, created on first start)`

No files are written outside the application data root.

## Screenshots

![01-login](screenshots/01-login.png)
![02-inventory](screenshots/02-inventory.png)
![03-template](screenshots/03-template.png)
![04-task-output](screenshots/04-task-output.png)
