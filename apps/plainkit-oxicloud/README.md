# OxiCloud for TerraMaster TOS 7

Docker app package of [OxiCloud](https://github.com/AtalayaLabs/OxiCloud) for the TOS 7 App Center.
Upstream project: https://github.com/AtalayaLabs/OxiCloud (MIT license). Images: `diocrafts/oxicloud:0.10.1`, `postgres:18.7-alpine3.25`, `busybox:1.37.0-musl` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a cloud with a folder and an upload arrow). It is not the OxiCloud logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: OxiCloud, MIT license, source code at https://github.com/AtalayaLabs/OxiCloud.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18163` | Web UI access (container port mapped to host port 18163) |
| File System: `DockerAppData/plainkit-oxicloud/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-oxicloud/`:

- `storage -> /app/storage (files in OxiCloud's storage format, thumbnails, search index, uploads in progress)`
- `db -> /var/lib/postgresql (PostgreSQL database with users, folders, shares, calendars and contacts)`
- `config -> /config (public-url.txt, the address used in share links and DAV help)`
- `secrets -> /secrets (database password, JWT secret and first admin password, generated on the first start)`
- `login -> /login (admin-password.txt, the first login of the admin account)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
OxiCloud keeps all files, calendars and contacts on the NAS. The package does not set up e-mail, webhooks or single sign-on, so the server contacts no outside service. The map of the Media page uses map data shipped in the image.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-login](screenshots/01-login.png)
![02-files](screenshots/02-files.png)
![03-photos-folder](screenshots/03-photos-folder.png)
![04-media](screenshots/04-media.png)
![05-calendar](screenshots/05-calendar.png)
![06-contacts](screenshots/06-contacts.png)
![07-share](screenshots/07-share.png)
![08-admin-users](screenshots/08-admin-users.png)
