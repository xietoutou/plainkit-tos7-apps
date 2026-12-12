# Pydio Cells for TerraMaster TOS 7

Docker app package of [Pydio Cells](https://github.com/pydio/cells) for the TOS 7 App Center.
Upstream project: https://github.com/pydio/cells (AGPL-3.0 license). Images: `pydio/cells:4.4.19`, `mariadb:11.8.10-noble`, `busybox:1.37.0-musl` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a folder with a share symbol). It is not the Pydio Cells logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Pydio Cells, AGPL-3.0 license, source code at https://github.com/pydio/cells.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18145` | Web UI access (container port mapped to host port 18145) |
| File System: `DockerAppData/plainkit-cells/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-cells/`:

- `data -> /var/cells (stored files, search indexes, keys, configuration and logs of Cells)`
- `db -> /var/lib/mysql (MariaDB database with users, workspaces, shares and the file tree)`
- `secrets -> /secrets (database passwords, generated on the first start, owner-only)`
- `login -> /login (first password of admin, and the place for the reset-admin-password file)`

No files are written outside the application data root.

## Screenshots

![01-files](screenshots/01-files.png)
![02-public](screenshots/02-public.png)
![03-home](screenshots/03-home.png)
