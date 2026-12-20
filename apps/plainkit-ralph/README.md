# Ralph for TerraMaster TOS 7

Docker app package of [Ralph](https://github.com/allegro/ralph) for the TOS 7 App Center.
Upstream project: https://github.com/allegro/ralph (Apache-2.0 license). Images: `allegro/ralph:20261216.1`, `allegro/ralph-static-nginx:20261216.1`, `mysql:8.4.13`, `valkey/valkey:9.2.2-alpine3.25`, `alpine:3.25.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a server rack with an asset tag). It is not the Ralph logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: ralph, Apache-2.0 license, source code at https://github.com/allegro/ralph.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18213` | Web UI access (container port mapped to host port 18213) |
| File System: `DockerAppData/plainkit-ralph/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-ralph/`:

- `db -> /var/lib/mysql (MySQL database with assets, history, users and permissions)`
- `data -> /data (media: uploaded attachments, .plainkit: marker of the last applied login file)`
- `logs -> /logs (ralph.log: errors and worker job lines)`
- `redis -> /data in the Valkey container (job queue)`
- `secrets -> /secrets (database, Valkey and Django secrets, generated on first start, owner-only)`
- `login -> /login (admin-password.txt with the superuser name and password)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Ralph keeps its data in the MySQL database in db/: assets (servers, racks, office equipment, licences, supports, networks, IP addresses, domains, certificates), their history, users (user name, optional name and e-mail, PBKDF2 password hashes, last sign-in, API tokens) and permission groups. data/media holds uploaded attachments, redis/ the job queue, logs/ralph.log errors and the job lines of the worker, secrets/ the database, Valkey and Django secret key, login/ the superuser name and password. No requests are logged. Ralph makes no outbound connections (statsd metrics and Sentry are off), and the pages load nothing from other hosts (checked).
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-back-office](screenshots/01-back-office.png)
![02-dc-assets](screenshots/02-dc-assets.png)
![03-dc-asset](screenshots/03-dc-asset.png)
![04-dc-view](screenshots/04-dc-view.png)
![05-attachments](screenshots/05-attachments.png)
![06-signin](screenshots/06-signin.png)
