# Nacos for TerraMaster TOS 7

Docker app package of [Nacos](https://github.com/alibaba/nacos) for the TOS 7 App Center.
Upstream project: https://github.com/alibaba/nacos (Apache-2.0 license). Images: `nacos/nacos-server:v3.3.1-slim` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a hub with connected services). It is not the Nacos logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Nacos, Apache-2.0 license, source code at https://github.com/alibaba/nacos.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18188` | Web UI access (container port mapped to host port 18188) |
| File System: `DockerAppData/plainkit-nacos/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-nacos/`:

- `data -> /home/nacos/data (Derby database, naming and Raft state, bundled AI resource data, .plainkit with the token key and server identity)`
- `logs -> /home/nacos/logs (application, GC and Derby logs)`
- `login -> /login (admin-password.txt, the sign-in of the administrator nacos)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Nacos keeps configurations with their history, service registrations, users, roles and permissions in the embedded Derby database and state files in data, the token key and server identity in data/.plainkit, and its logs in logs. The console loads nothing from other sites (the documentation, marketplace and enterprise links are plain links). Nacos contacts other servers only when you import AI resources from an online registry, for example the official MCP registry or skills.sh, and when applications you run connect to it.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-sign-in](screenshots/01-sign-in.png)
![02-configurations](screenshots/02-configurations.png)
![03-edit-configuration](screenshots/03-edit-configuration.png)
![04-services](screenshots/04-services.png)
