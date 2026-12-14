# Casdoor for TerraMaster TOS 7

Docker app package of [Casdoor](https://github.com/casdoor/casdoor) for the TOS 7 App Center.
Upstream project: https://github.com/casdoor/casdoor (Apache-2.0 license). Images: `casbin/casdoor:v4.37.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a door with a keyhole). It is not the Casdoor logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Casdoor, Apache-2.0 license, source code at https://github.com/casdoor/casdoor.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18155` | Web UI access (container port mapped to host port 18155) |
| File System: `DockerAppData/plainkit-casdoor/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-casdoor/`:

- `data -> /data (casdoor.db: the SQLite database with organizations, users, applications, providers, certificates and settings, base-url.txt: the optional fixed address)`
- `files -> /files (avatars and files uploaded through a Local File System storage provider)`
- `sessions -> /tmp (sign-in sessions, kept so a restart signs nobody out)`
- `login -> /login (the first password of the administrator built-in/admin, and the place for the reset-admin-password file)`

No files are written outside the application data root.

## Screenshots

![01-login](screenshots/01-login.png)
![02-applications](screenshots/02-applications.png)
![03-users](screenshots/03-users.png)
![04-app-signin](screenshots/04-app-signin.png)
