# myTinyTodo for TerraMaster TOS 7

Docker app package of [myTinyTodo](https://github.com/maxpozdeev/mytinytodo) for the TOS 7 App Center.
Upstream project: https://github.com/maxpozdeev/mytinytodo (GPL-2.0-or-later license). Images: `maxpozdeev/mytinytodo:1.8.7-apache` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a checklist). It is not the myTinyTodo logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: myTinyTodo, GPL-2.0-or-later license, source code at https://github.com/maxpozdeev/mytinytodo.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18135` | Web UI access (container port mapped to host port 18135) |
| File System: `DockerAppData/plainkit-mytinytodo/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-mytinytodo/`:

- `db -> /var/www/html/db (SQLite database todolist.db with lists, tasks and settings, and docker-config.php with the random salt)`
- `login -> /login (first password, generated on the first start, and the place for the reset-admin-password file)`

No files are written outside the application data root.

## Screenshots

![01-todo](screenshots/01-todo.png)
![02-work](screenshots/02-work.png)
![03-settings](screenshots/03-settings.png)
