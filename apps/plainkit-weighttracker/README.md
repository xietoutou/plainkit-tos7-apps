# Weight Tracker for TerraMaster TOS 7

Docker app package of [Weight Tracker](https://github.com/Yusseiin/WeightTracker) for the TOS 7 App Center.
Upstream project: https://github.com/Yusseiin/WeightTracker (MIT license). Images: `yusseiin/weighttracker:v0.0.40` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a bathroom scale with a falling trend line). It is not the Weight Tracker logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Weight Tracker, MIT license, source code at https://github.com/Yusseiin/WeightTracker.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18236` | Web UI access (container port mapped to host port 18236) |
| File System: `DockerAppData/plainkit-weighttracker/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-weighttracker/`:

- `config -> /config (users, session key, API tokens, settings, entries and photos of each user)`
- `login -> /login (login.txt with the admin user name and password)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Weight Tracker keeps everything as JSON files in config/: the users (users.json with bcrypt password hashes), the session key (.session-secret), the API tokens (stored hashed), each user's settings and entries (weight, water, steps, blood pressure, medication, injections, body measurements) and the photos attached to entries. login/ holds the first admin password. Weight Tracker has no telemetry or update check and connects to no other host. The web fonts are part of the app, the browser contacts only the app. The bug icon in the header is a plain link to the project's issue page on GitHub, opened only when clicked.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-chart](screenshots/01-chart.png)
![02-history](screenshots/02-history.png)
![03-add-entry](screenshots/03-add-entry.png)
![04-blood-pressure](screenshots/04-blood-pressure.png)
![05-settings](screenshots/05-settings.png)
![06-users](screenshots/06-users.png)
![07-phone](screenshots/07-phone.png)
