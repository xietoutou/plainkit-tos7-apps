# Group-Office for TerraMaster TOS 7

Docker app package of [Group-Office](https://github.com/Intermesh/groupoffice) for the TOS 7 App Center.
Upstream project: https://github.com/Intermesh/groupoffice (AGPL-3.0 license). Images: `intermesh/groupoffice:26.0.67`, `mariadb:11.8.10-noble`, `busybox:1.37.0-musl` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a calendar sheet and an envelope). It is not the Group-Office logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Group-Office, AGPL-3.0 license, source code at https://github.com/Intermesh/groupoffice.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18150` | Web UI access (container port mapped to host port 18150) |
| File System: `DockerAppData/plainkit-groupoffice/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-groupoffice/`:

- `config -> /etc/groupoffice (config.php with the database settings, written on the first start)`
- `data -> /var/lib/groupoffice (files of the users, e-mail attachments, the log and the cache)`
- `db -> /var/lib/mysql (MariaDB database with users, calendars, contacts, tasks, notes and settings)`
- `secrets -> /secrets (database passwords, generated on the first start)`
- `login -> /login (first password of the user admin, and the place for the reset-admin-password file)`

No files are written outside the application data root.

## Screenshots

![01-calendar](screenshots/01-calendar.png)
![02-addressbook](screenshots/02-addressbook.png)
![03-tasks](screenshots/03-tasks.png)
