# Elsa Workflows for TerraMaster TOS 7

Docker app package of [Elsa Workflows](https://github.com/elsa-workflows/elsa-core) for the TOS 7 App Center.
Upstream project: https://github.com/elsa-workflows/elsa-core (MIT license). Images: `elsaworkflows/elsa-server-and-studio-v3:3.11.1` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a small flowchart). It is not the Elsa Workflows logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Elsa Workflows, MIT license, source code at https://github.com/elsa-workflows/elsa-core.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18186` | Web UI access (container port mapped to host port 18186) |
| File System: `DockerAppData/plainkit-elsa/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-elsa/`:

- `data -> /app/App_Data (SQLite database elsa.db, lock files, .plainkit with the sign-in key)`
- `login -> /login (admin-password.txt, the sign-in of the administrator)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Elsa Workflows keeps everything on the NAS: workflow definitions, runs with their execution logs, users and roles in the SQLite database in data, and the sign-in key in data/.plainkit. The web pages load nothing from other sites (the documentation and GitHub buttons are plain links). The app contacts other servers only when a workflow you build does so, for example with an HTTP request activity.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-sign-in](screenshots/01-sign-in.png)
![02-dashboard](screenshots/02-dashboard.png)
![03-workflow-designer](screenshots/03-workflow-designer.png)
![04-workflow-instances](screenshots/04-workflow-instances.png)
