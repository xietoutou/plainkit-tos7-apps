# NetBox for TerraMaster TOS 7

Docker app package of [NetBox](https://github.com/netbox-community/netbox) for the TOS 7 App Center.
Upstream project: https://github.com/netbox-community/netbox (Apache-2.0 license). Images: `netboxcommunity/netbox:v4.7-5.1.2`, `postgres:16.16-alpine3.25`, `valkey/valkey:9.2.2-alpine3.25`, `alpine:3.25.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon is the upstream NetBox icon (netbox/project-static/img/netbox_icon.svg), used unchanged apart from whitespace and size attributes.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: NetBox, Apache-2.0 license, source code at https://github.com/netbox-community/netbox.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18087` | Web UI access (container port mapped to host port 18087) |
| File System: `DockerAppData/plainkit-netbox/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-netbox/`:

- `media -> /opt/netbox/netbox/media (image attachments and thumbnails)`
- `scripts -> /opt/netbox/netbox/scripts (uploaded custom scripts)`
- `reports -> /opt/netbox/netbox/reports (legacy reports folder)`
- `db -> /var/lib/postgresql/data (PostgreSQL database with all NetBox objects and the change log)`
- `redis -> /data (Valkey data for the background job queue and cache)`
- `login -> /login (admin-password.txt, the generated password of the admin account)`
- `secrets -> /run/secrets (random database and cache passwords, secret key and API token pepper, created on first start, owner-only)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-login](screenshots/01-login.png)
![02-home](screenshots/02-home.png)
![03-site](screenshots/03-site.png)
![04-device](screenshots/04-device.png)
![05-prefix-ips](screenshots/05-prefix-ips.png)
![06-script-job](screenshots/06-script-job.png)
![07-after-reinstall](screenshots/07-after-reinstall.png)
