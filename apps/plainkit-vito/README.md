# Vito for TerraMaster TOS 7

Docker app package of [Vito](https://github.com/vitodeploy/vito) for the TOS 7 App Center.
Upstream project: https://github.com/vitodeploy/vito (AGPL-3.0 license). Images: `vitodeploy/vito:4.3.0`, `valkey/valkey:9.2.2-alpine3.25`, `alpine:3.25.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a server rack with a rocket). It is not the Vito logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Vito, AGPL-3.0 license, source code at https://github.com/vitodeploy/vito.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18225` | Web UI access (container port mapped to host port 18225) |
| File System: `DockerAppData/plainkit-vito/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-vito/`:

- `storage -> /var/www/html/storage (Vito: SQLite database, SSH key pair, server and app logs, code editor)`
- `plugins -> /var/www/html/app/Vito/Plugins (installed plugins)`
- `redis -> /data (Valkey: sessions, cache, job queue)`
- `secrets -> /secrets (application key, Valkey password, WebSocket secret, owner-only)`
- `login -> /login (admin-password.txt with the admin e-mail address and password)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Vito keeps its data in storage/: the SQLite database (accounts with password hashes, e-mail addresses and two-factor secrets, projects, servers with their addresses, sites, scripts and API keys, the server, source-control, storage and DNS provider credentials you add, encrypted with the application key, and notification channel addresses), Vito's SSH key pair (the private key owner-only), server and deployment logs, app logs and the code editor files. plugins/ holds installed plugins. redis/ holds the Valkey data (sessions, cache and the job queue). secrets/ holds the application key, the Valkey password and the WebSocket secret, owner-only. login/ holds the admin e-mail address and password. Vito connects to the servers and the providers that are added, to github.com and api.github.com for plugins, and at first start to registry.npmjs.org for the code editor (checked against a fixed SHA-512). The pages load nothing from other hosts except api.github.com on the Available tab of Admin, Plugins (checked, with the Bunny Fonts links removed and the code editor served by the app).
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-create-server](screenshots/01-create-server.png)
![02-console](screenshots/02-console.png)
![03-script-editor](screenshots/03-script-editor.png)
![04-scripts](screenshots/04-scripts.png)
![05-plugins](screenshots/05-plugins.png)
![06-queue](screenshots/06-queue.png)
![07-signin](screenshots/07-signin.png)
