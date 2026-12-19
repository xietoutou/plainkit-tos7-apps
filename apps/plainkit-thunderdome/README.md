# Thunderdome for TerraMaster TOS 7

Docker app package of [Thunderdome](https://github.com/StevenWeathers/thunderdome-planning-poker) for the TOS 7 App Center.
Upstream project: https://github.com/StevenWeathers/thunderdome-planning-poker (Apache-2.0 license). Images: `stevenweathers/thunderdome-planning-poker:v5.49.1`, `postgres:17.12-alpine3.25`, `busybox:1.37.0-musl` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (three planning poker cards with a lightning bolt). It is not the Thunderdome logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Thunderdome, Apache-2.0 license, source code at https://github.com/StevenWeathers/thunderdome-planning-poker.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18199` | Web UI access (container port mapped to host port 18199) |
| File System: `DockerAppData/plainkit-thunderdome/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-thunderdome/`:

- `db -> /var/lib/postgresql/data (PostgreSQL database with users, sessions, games, retros, storyboards, teams, projects, wiki pages and files)`
- `secrets -> /etc/thunderdome (config.yaml with the database password and the cookie and encryption keys, generated on the first start, owner-only)`
- `login -> /login (admin-password.txt with the admin email and password)`
- `tools -> /tools (a copy of the busybox program from the busybox image, used only for the health check of the app container, which has no shell)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Thunderdome keeps its PostgreSQL database on the NAS: users with their names, email addresses and password hashes, sessions, games with stories and votes, retros with their items and action items, storyboards, teams, organizations, projects, work items, wiki pages and uploaded files. secrets holds the database password and the keys that sign the session cookies and encrypt join codes and tokens for other tools, all owner-only. login holds the admin email and password. The app sends no analytics or telemetry, e-mail is off and avatars are generated on the NAS. The web pages load the Rajdhani font from Google Fonts (fonts.googleapis.com and fonts.gstatic.com), so Google sees the address of the browser. Other connections are made only for features you set up, such as Jira, GitHub, GitLab or Linear imports, outbound webhooks and videos or boards embedded in wiki pages.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-sign-in](screenshots/01-sign-in.png)
![02-dashboard](screenshots/02-dashboard.png)
![03-poker-game](screenshots/03-poker-game.png)
![04-retro](screenshots/04-retro.png)
![05-team](screenshots/05-team.png)
![06-admin](screenshots/06-admin.png)
