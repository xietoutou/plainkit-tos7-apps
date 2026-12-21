# Raytha for TerraMaster TOS 7

Docker app package of [Raytha](https://github.com/RaythaHQ/raytha) for the TOS 7 App Center.
Upstream project: https://github.com/RaythaHQ/raytha (MIT license). Images: `raythahq/raytha:2.0.1`, `postgres:18.7-alpine3.25`, `nginxinc/nginx-unprivileged:1.31.7-alpine3.24`, `alpine:3.25.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a web page with a picture and lines of text). It is not the Raytha logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Raytha, MIT license, source code at https://github.com/RaythaHQ/raytha.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18223` | Web UI access (container port mapped to host port 18223) |
| File System: `DockerAppData/plainkit-raytha/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-raytha/`:

- `db -> /var/lib/postgresql (PostgreSQL data)`
- `uploads -> /data (uploaded media and theme files, in user-uploads/)`
- `secrets -> /secrets (database password and login marker, owner-only)`
- `login -> /login (admin-password.txt with the administrator e-mail address and password)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Raytha keeps its data in db/ (PostgreSQL: accounts of administrators and website members with password hashes and e-mail addresses, content, pages, templates, settings including any mail server password, audit, e-mail and webhook logs, and the keys that sign the sign-in cookies) and uploads/ (uploaded media and theme files). secrets/ holds the database password and a marker of the last applied login file, owner-only. login/ holds the administrator e-mail address and password. Visitors can create member accounts on the website, as in Raytha's default. Nothing connects out unless an administrator sets up e-mail, webhooks or functions, and the pages load nothing from other hosts (checked; the Google Fonts links of the administration are removed by the web server).
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-website](screenshots/01-website.png)
![02-posts](screenshots/02-posts.png)
![03-editor](screenshots/03-editor.png)
![04-media](screenshots/04-media.png)
![05-site-pages](screenshots/05-site-pages.png)
![06-public-posts](screenshots/06-public-posts.png)
![07-signin](screenshots/07-signin.png)
