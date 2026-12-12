# LimeSurvey for TerraMaster TOS 7

Docker app package of [LimeSurvey](https://github.com/LimeSurvey/LimeSurvey) for the TOS 7 App Center.
Upstream project: https://github.com/LimeSurvey/LimeSurvey (GPL-2.0-or-later license). Images: `martialblog/limesurvey:7.13.0-261130-apache`, `mariadb:11.8.10-noble` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a clipboard with answer options and a bar chart). It is not the LimeSurvey logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: LimeSurvey, GPL-2.0-or-later license, source code at https://github.com/LimeSurvey/LimeSurvey.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18151` | Web UI access (container port mapped to host port 18151) |
| File System: `DockerAppData/plainkit-limesurvey/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-limesurvey/`:

- `config -> /var/www/html/application/config (config.php written on the first start, security.php with the encryption keys, allowed_hosts.php, and the image's own files copied on every start)`
- `upload -> /var/www/html/upload (files uploaded by participants and admins, survey resources and custom themes)`
- `db -> /var/lib/mysql (MariaDB database with surveys, responses, participants and users)`
- `secrets -> /secrets (database passwords, generated on the first start)`
- `login -> /login (first password of the user admin, and the place for the reset-admin-password file)`

No files are written outside the application data root.

## Screenshots

![01-editor](screenshots/01-editor.png)
![02-share](screenshots/02-share.png)
![03-results](screenshots/03-results.png)
