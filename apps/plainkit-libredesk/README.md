# Libredesk for TerraMaster TOS 7

Docker app package of [Libredesk](https://github.com/abhinavxd/libredesk) for the TOS 7 App Center.
Upstream project: https://github.com/abhinavxd/libredesk (AGPL-3.0 license). Images: `libredesk/libredesk:v2.10.0`, `postgres:16.16-alpine3.25`, `redis:8.12.2`, `nginxinc/nginx-unprivileged:1.31.7-alpine3.24`, `alpine:3.25.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon is the upstream Libredesk mark (static/public/launcher-logo-black.png) traced to SVG without changes to its shapes or colours.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Libredesk, AGPL-3.0 license, source code at https://github.com/abhinavxd/libredesk.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18108` | Web UI access (container port mapped to host port 18108) |
| File System: `DockerAppData/plainkit-libredesk/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-libredesk/`:

- `db -> /var/lib/postgresql/data (PostgreSQL database: conversations, contacts, settings)`
- `redis -> /data (Redis: sessions and queues)`
- `uploads -> /libredesk/uploads (attachments and uploaded images)`
- `secrets -> /secrets (database and Redis passwords and the encryption key, generated on first start)`
- `login -> /login (initial password of the System user, generated on first start)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-sign-in](screenshots/01-sign-in.png)
![02-agent-conversation](screenshots/02-agent-conversation.png)
![03-chat-widget](screenshots/03-chat-widget.png)
![04-after-reinstall](screenshots/04-after-reinstall.png)
