# Excaliself for TerraMaster TOS 7

Docker app package of [Excaliself](https://github.com/maciekzygmunt/excaliself) for the TOS 7 App Center.
Upstream project: https://github.com/maciekzygmunt/excaliself (MIT license). Images: `maciekzygmunt/excaliself:0.18.0`, `postgres:17.12-alpine3.25`, `nginxinc/nginx-unprivileged:1.31.7-alpine3.24`, `alpine:3.25.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a whiteboard with a hand-drawn box, an arrow, a circle and two cursors). It is not the Excaliself or Excalidraw logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Excaliself, MIT license, source code at https://github.com/maciekzygmunt/excaliself.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18171` | Web UI access (container port mapped to host port 18171) |
| File System: `DockerAppData/plainkit-excaliself/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-excaliself/`:

- `db -> /var/lib/postgresql/data (PostgreSQL database with drawings, images, folders, the team library, comments, shares, users, sessions, invites and access tokens)`
- `login -> /login (admin-password.txt, email and first password of the admin account)`
- `config -> /config (base-url.txt, the public address, empty by default and only needed for single sign-on and OAuth sign-in of AI assistants)`
- `secrets -> /secrets (database password and the secret that signs sessions, generated on first start)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Excaliself keeps its PostgreSQL database on the NAS: drawings and pasted images, folders, stars, the team library, comments, share links, users with their email addresses and password hashes, sign-in sessions with the IP address and browser, invites, password reset links and access tokens for AI assistants. The app sends no analytics or telemetry. Outside services are contacted only when you use them: websites you embed in a drawing load from their own sites, Browse libraries opens libraries.excalidraw.com, and the Excalidraw+ import calls api.excalidraw.com with the API key you enter. Single sign-on is off unless you set it up.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-sign-in](screenshots/01-sign-in.png)
![02-drawings](screenshots/02-drawings.png)
![03-live-editing](screenshots/03-live-editing.png)
![04-members](screenshots/04-members.png)
