# Plainpad for TerraMaster TOS 7

Docker app package of [Plainpad](https://github.com/alextselegidis/plainpad) for the TOS 7 App Center.
Upstream project: https://github.com/alextselegidis/plainpad (GPL-3.0 license). Images: `alextselegidis/plainpad:1.2.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a note sheet with a pencil). It is not the Plainpad logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Plainpad, GPL-3.0 license, source code at https://github.com/alextselegidis/plainpad.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18136` | Web UI access (container port mapped to host port 18136) |
| File System: `DockerAppData/plainkit-plainpad/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-plainpad/`:

- `data -> /data (SQLite database plainpad.sqlite with users and notes, and app-key, the key that encrypted notes need)`
- `storage -> /var/www/html/storage (Laravel logs and cache)`
- `login -> /login (first password, generated on the first start, and the place for the reset-admin-password file)`

No files are written outside the application data root.

## Screenshots

![01-notes](screenshots/01-notes.png)
![02-users](screenshots/02-users.png)
![03-profile](screenshots/03-profile.png)
