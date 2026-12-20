# Kolibri for TerraMaster TOS 7

Docker app package of [Kolibri](https://github.com/learningequality/kolibri) for the TOS 7 App Center.
Upstream project: https://github.com/learningequality/kolibri (MIT license). Images: `learningequality/kolibri:0.19.5` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a tablet with a play button under a graduation cap). It is not the Kolibri logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Kolibri, MIT license, source code at https://github.com/learningequality/kolibri.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18209` | Web UI access (container port mapped to host port 18209) |
| File System: `DockerAppData/plainkit-kolibri/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-kolibri/`:

- `data -> /kolibri (KOLIBRI_HOME: SQLite databases with users and progress, settings, logs and the imported channels in content/)`
- `login -> /login (admin-password.txt with the super admin user name and password)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Kolibri keeps everything in data/: its SQLite databases with the facility, the user accounts (user name, full name, optional gender, birth year and ID number, PBKDF2 password hashes), roles, classes and groups, lessons and quizzes, each learner's progress, answers and session logs, the device settings, the imported channels and their files in data/content and its log files in data/logs (with the client IP address of each request). The statistics pingback to telemetry.learningequality.org is turned off. The server connects to studio.learningequality.org only when an admin opens the Kolibri Library or imports channels from it, and to another Kolibri server only when an admin adds it or syncs with it. Zeroconf (mDNS) announcement and discovery are turned off. The pages load nothing from other hosts (checked).
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01](screenshots/01.png)
![02](screenshots/02.png)
![03](screenshots/03.png)
![04](screenshots/04.png)
![05](screenshots/05.png)
![06](screenshots/06.png)
