# MyBB for TerraMaster TOS 7

Docker app package of [MyBB](https://github.com/mybb/mybb) for the TOS 7 App Center.
Upstream project: https://github.com/mybb/mybb (LGPL-3.0 license). Images: `mybb/mybb:1.8.41`, `mysql:8.4.13`, `nginxinc/nginx-unprivileged:1.31.7-alpine3.24`, `alpine:3.25.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (two speech bubbles). It is not the MyBB logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: MyBB, LGPL-3.0 license, source code at https://github.com/mybb/mybb.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18222` | Web UI access (container port mapped to host port 18222) |
| File System: `DockerAppData/plainkit-mybb/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-mybb/`:

- `db -> /var/lib/mysql (MySQL data)`
- `html -> /var/www/html (MyBB files, settings, uploads, cache, backups)`
- `secrets -> /secrets (database passwords, owner-only, install and login markers)`
- `login -> /login (admin-password.txt with the administrator name and password)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
MyBB keeps its data in db/ (MySQL: accounts with password hashes and e-mail addresses, posts, private messages, the IP addresses of posts, sign-ins and registrations, sessions and logs) and html/ (the MyBB files, uploads/ with attachments and avatars, cache/, admin/backups/, inc/config.php with the database password, owner-only). secrets/ holds the database passwords and markers of the install and the last applied login file. login/ holds the administrator name and password. Guests can read the board, as in MyBB's default. MyBB's Version Check task connects to mybb.com and the MyBB blog feed once a week (it can be turned off in the Task Manager). Nothing else connects out, and the pages load nothing from other hosts (checked).
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-board](screenshots/01-board.png)
![02-forum](screenshots/02-forum.png)
![03-thread](screenshots/03-thread.png)
![04-new-thread](screenshots/04-new-thread.png)
![05-admin-forums](screenshots/05-admin-forums.png)
![06-admin-users](screenshots/06-admin-users.png)
![07-signin](screenshots/07-signin.png)
