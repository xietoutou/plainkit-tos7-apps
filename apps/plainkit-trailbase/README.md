# TrailBase for TerraMaster TOS 7

Docker app package of [TrailBase](https://github.com/trailbaseio/trailbase) for the TOS 7 App Center.
Upstream project: https://github.com/trailbaseio/trailbase (OSL-3.0 license). Images: `trailbase/trailbase:0.37.5` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon is the upstream TrailBase favicon (assets/favicon.svg) with only the Inkscape editor metadata removed.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: TrailBase, OSL-3.0 license, source code at https://github.com/trailbaseio/trailbase.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18117` | Web UI access (container port mapped to host port 18117) |
| File System: `DockerAppData/plainkit-trailbase/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-trailbase/`:

- `depot -> /app/traildepot (SQLite databases, config.textproto, migrations, uploaded files, backups and the token signing keys)`
- `login -> /login (first password of the admin account admin@example.com, generated on first start)`

No files are written outside the application data root.

## Screenshots

![01-login](screenshots/01-login.png)
![02-dashboard](screenshots/02-dashboard.png)
![03-table](screenshots/03-table.png)
![04-sql-editor](screenshots/04-sql-editor.png)
![05-api-access](screenshots/05-api-access.png)
![06-accounts](screenshots/06-accounts.png)
