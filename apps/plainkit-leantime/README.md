# Leantime for TerraMaster TOS 7

Docker app package of [Leantime](https://github.com/Leantime/leantime) for the TOS 7 App Center.
Upstream project: https://github.com/Leantime/leantime (AGPL-3.0 license). Images: `leantime/leantime:3.17.0`, `mariadb:11.8.10-noble`, `alpine:3.25.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon is the clock mark from the upstream Leantime logo (public/assets/images/logo_blue.svg) in white on the blue-to-green gradient of upstream's app icon (icon-512.png).

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Leantime, AGPL-3.0 license, source code at https://github.com/Leantime/leantime.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18088` | Web UI access (container port mapped to host port 18088) |
| File System: `DockerAppData/plainkit-leantime/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-leantime/`:

- `userfiles -> /var/www/html/userfiles (files uploaded to projects, to-dos and comments)`
- `public-userfiles -> /var/www/html/public/userfiles (public files such as the company logo)`
- `plugins -> /var/www/html/app/Plugins (plugins you install yourself)`
- `logs -> /var/www/html/storage/logs (application log)`
- `db -> /var/lib/mysql (MariaDB database with projects, to-dos, users and settings)`
- `secrets -> /secrets (random database passwords and session key, created on first start, owner-only)`

No files are written outside the application data root.

## Screenshots

![01-install](screenshots/01-install.png)
![02-account](screenshots/02-account.png)
![03-dashboard](screenshots/03-dashboard.png)
![04-kanban](screenshots/04-kanban.png)
![05-project](screenshots/05-project.png)
![06-files](screenshots/06-files.png)
![07-after-reinstall](screenshots/07-after-reinstall.png)
