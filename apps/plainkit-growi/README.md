# GROWI for TerraMaster TOS 7

Docker app package of [GROWI](https://github.com/growilabs/growi) for the TOS 7 App Center.
Upstream project: https://github.com/growilabs/growi (MIT license). Images: `growilabs/growi:8.0.14`, `mongo:8.0.40-noble`, `busybox:1.37.0-musl` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (an open book with a sprout growing from it). It is not the GROWI logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: GROWI, MIT license, source code at https://github.com/growilabs/growi.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18200` | Web UI access (container port mapped to host port 18200) |
| File System: `DockerAppData/plainkit-growi/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-growi/`:

- `db -> /data/db (MongoDB database with pages, revisions, comments, users, groups, sessions and settings)`
- `configdb -> /data/configdb (MongoDB replica set configuration)`
- `data -> /data (uploads folder with the attachments)`
- `export -> /tmp/page-bulk-export (temporary files of page exports)`
- `secrets -> /secrets (MongoDB password and key file, password seed, growi.env, generated on the first start, owner-only)`
- `login -> /login (admin-password.txt with the admin username and password)`
- `tools -> /tools (a copy of the busybox program from the busybox image, used only for the health check of the app container, which has no shell)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
GROWI keeps its MongoDB database on the NAS: pages with every revision, comments, tags, bookmarks, user groups, users with their names, email addresses and password hashes (SHA-256 with the site's password seed), sessions and settings. Attachments are files in data/uploads. secrets holds the MongoDB password and key file, the password seed and growi.env with the database address and the first admin login, all owner-only. login holds the admin username and password. OpenTelemetry telemetry is turned off, e-mail is off and Gravatar pictures are off unless a user turns them on. The pages load the draw.io viewer script from embed.diagrams.net, so that site sees the address of the browser. Other connections are made only for features you use: the draw.io editor (embed.diagrams.net), PlantUML diagrams (plantuml.com), plugins installed from GitHub, single sign-on, Slack and AI providers you set up.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-sign-in](screenshots/01-sign-in.png)
![02-home](screenshots/02-home.png)
![03-page](screenshots/03-page.png)
![04-editor](screenshots/04-editor.png)
![05-meeting](screenshots/05-meeting.png)
![06-admin-security](screenshots/06-admin-security.png)
