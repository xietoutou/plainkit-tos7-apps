# rotki for TerraMaster TOS 7

Docker app package of [rotki](https://github.com/rotki/rotki) for the TOS 7 App Center.
Upstream project: https://github.com/rotki/rotki (AGPL-3.0 license). Images: `rotki/rotki:v1.44.3`, `busybox:1.37.0-musl` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon is the upstream rotki logo (/opt/rotki/frontend/address-import/img/rotki.svg in the image), unchanged apart from a square, padded viewBox and size attributes.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: rotki, AGPL-3.0 license, source code at https://github.com/rotki/rotki.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18091` | Web UI access (container port mapped to host port 18091) |
| File System: `DockerAppData/plainkit-rotki/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-rotki/`:

- `data -> /data (encrypted user databases, global price and asset database)`
- `logs -> /logs (rotki log files)`
- `config -> /config (optional rotki_config.json)`
- `secrets -> /secrets (random session key for the API, created on first start, owner-only)`
- `launcher -> /launcher (copy of the static busybox from the busybox image, used to read the session key file because the rotki image has no shell)`

No files are written outside the application data root.

## Screenshots

![01-welcome](screenshots/01-welcome.png)
![02-credentials](screenshots/02-credentials.png)
![03-dashboard](screenshots/03-dashboard.png)
![04-manual-balances](screenshots/04-manual-balances.png)
![05-dashboard-total](screenshots/05-dashboard-total.png)
![06-settings](screenshots/06-settings.png)
![07-after-reinstall](screenshots/07-after-reinstall.png)
