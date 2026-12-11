# Rocket.Chat for TerraMaster TOS 7

Docker app package of [Rocket.Chat](https://github.com/RocketChat/Rocket.Chat) for the TOS 7 App Center.
Upstream project: https://github.com/RocketChat/Rocket.Chat (MIT license). Images: `rocketchat/rocket.chat:8.9.2`, `mongo:8.0.40-noble`, `nginxinc/nginx-unprivileged:1.31.7-alpine3.24`, `alpine:3.25.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon is the upstream Rocket.Chat favicon mark, unchanged and centred on a white rounded square.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Rocket.Chat, MIT license, source code at https://github.com/RocketChat/Rocket.Chat.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18098` | Web UI access (container port mapped to host port 18098) |
| File System: `DockerAppData/plainkit-rocketchat/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-rocketchat/`:

- `db -> /data/db (MongoDB database with accounts, messages and, by default, uploaded files)`
- `configdb -> /data/configdb (MongoDB config directory, normally empty)`
- `uploads -> /app/uploads (only used if, under Administration > Settings > File Upload, storage is set to FileSystem with the path /app/uploads)`
- `secrets -> /secrets (database password and replica-set key file, generated on first start; read-only for MongoDB and Rocket.Chat)`
- `login -> /login (admin-password.txt, generated on first start)`

No files are written outside the application data root.

## Screenshots

![01-login](screenshots/01-login.png)
![02-home](screenshots/02-home.png)
![03-admin-users](screenshots/03-admin-users.png)
![04-general](screenshots/04-general.png)
![05-family-group](screenshots/05-family-group.png)
![06-direct-message](screenshots/06-direct-message.png)
![07-after-reinstall](screenshots/07-after-reinstall.png)
