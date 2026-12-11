# Mattermost for TerraMaster TOS 7

Docker app package of [Mattermost](https://github.com/mattermost/mattermost) for the TOS 7 App Center.
Upstream project: https://github.com/mattermost/mattermost (AGPL-3.0 / MIT license). Images: `mattermost/mattermost-team-edition:12.1.1`, `postgres:16.16-alpine3.25`, `alpine:3.25.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon is the upstream Mattermost mark (docs/site/static/img/brand/icon-white.svg) placed on a dark blue rounded square.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Mattermost Team Edition, AGPL-3.0 / MIT license, source code at https://github.com/mattermost/mattermost.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18102` | Web UI access (container port mapped to host port 18102) |
| File System: `DockerAppData/plainkit-mattermost/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-mattermost/`:

- `config -> /mattermost/config (config.json with all settings and the database connection, mode 600)`
- `data -> /mattermost/data (uploaded files and images)`
- `db -> /var/lib/postgresql/data (PostgreSQL database with accounts, teams, channels and messages)`
- `plugins -> /mattermost/plugins (installed server plugins)`
- `client-plugins -> /mattermost/client/plugins (web parts of installed plugins)`
- `logs -> /mattermost/logs (mattermost.log)`
- `secrets -> /secrets (database password, generated on first start)`

No files are written outside the application data root.

## Screenshots

![01-onboarding](screenshots/01-onboarding.png)
![02-channel-with-file](screenshots/02-channel-with-file.png)
![03-direct-message](screenshots/03-direct-message.png)
![04-site-url](screenshots/04-site-url.png)
![05-after-reinstall](screenshots/05-after-reinstall.png)
