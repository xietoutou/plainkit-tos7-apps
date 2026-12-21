# Habitat for TerraMaster TOS 7

Docker app package of [Habitat](https://github.com/carlnewton/habitat) for the TOS 7 App Center.
Upstream project: https://github.com/carlnewton/habitat (AGPL-3.0 license). Images: `carlnewton/habitat:1.8.1`, `postgres:18.7-alpine3.25`, `alpine:3.25.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a house and a map pin). It is not the Habitat logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Habitat, AGPL-3.0 license, source code at https://github.com/carlnewton/habitat.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18226` | Web UI access (container port mapped to host port 18226) |
| File System: `DockerAppData/plainkit-habitat/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-habitat/`:

- `db -> /var/lib/postgresql (PostgreSQL: accounts, posts, comments, settings)`
- `uploads -> /uploads (photos and thumbnails)`
- `secrets -> /secrets (database password, application secret, encryption key, owner-only)`
- `login -> /login (admin-password.txt with the admin e-mail address, password, username and address)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Habitat keeps its data in the PostgreSQL database in db/: accounts (usernames, e-mail addresses, password hashes and preferences), posts with their places on the map, comments, hearts, reports, notifications, moderation logs and the settings, with the mail server password encrypted with the encryption key. uploads/ holds the photos and their thumbnails. secrets/ holds the database password, the application secret and the encryption key, owner-only. login/ holds the admin e-mail address, password, username and address. Habitat connects only to the mail server that is set (and to an S3 bucket if one is chosen for photos). The pages load map tiles from tile.openstreetmap.org and nothing else from other hosts.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-home](screenshots/01-home.png)
![02-post](screenshots/02-post.png)
![03-create](screenshots/03-create.png)
![04-settings](screenshots/04-settings.png)
![05-admin](screenshots/05-admin.png)
![06-categories](screenshots/06-categories.png)
![07-about](screenshots/07-about.png)
