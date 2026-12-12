# GlitchTip for TerraMaster TOS 7

Docker app package of [GlitchTip](https://gitlab.com/glitchtip/glitchtip-backend) for the TOS 7 App Center.
Upstream project: https://gitlab.com/glitchtip/glitchtip-backend (MIT license). Images: `glitchtip/glitchtip:7.0.1`, `postgres:18.7-alpine3.25`, `busybox:1.37.0-musl` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a bug inside a warning sign). It is not the GlitchTip logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: GlitchTip, MIT license, source code at https://gitlab.com/glitchtip/glitchtip-backend.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18132` | Web UI access (container port mapped to host port 18132) |
| File System: `DockerAppData/plainkit-glitchtip/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-glitchtip/`:

- `db -> /var/lib/postgresql (PostgreSQL database with users, organizations, projects, issues, events, monitors and settings)`
- `uploads -> /code/uploads (source maps and debug files uploaded with sentry-cli)`
- `mail -> /mail (e-mails saved as files when no mail server is set)`
- `config -> /config (public-url.txt: the address put into DSNs and links, email.txt: the optional SMTP server)`
- `secrets -> /secrets (database password, secret key and the first password of admin@glitchtip.example, generated on first start, owner-only)`
- `login -> /login (first password of admin@glitchtip.example, and the place for the reset-admin-password file)`

No files are written outside the application data root.

## Screenshots

![01-issues](screenshots/01-issues.png)
![02-issue](screenshots/02-issue.png)
![03-uptime](screenshots/03-uptime.png)
![04-dsn](screenshots/04-dsn.png)
