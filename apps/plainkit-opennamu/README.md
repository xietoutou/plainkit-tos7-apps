# openNAMU for TerraMaster TOS 7

Docker app package of [openNAMU](https://github.com/openNAMU/openNAMU) for the TOS 7 App Center.
Upstream project: https://github.com/openNAMU/openNAMU (BSD-3-Clause license). Images: `opennamu/opennamu:v4.22.0.4`, `keinos/sqlite3:3.55.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (an open book with a leaf). It is not the openNAMU logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: openNAMU, BSD-3-Clause license, source code at https://github.com/openNAMU/openNAMU.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18208` | Web UI access (container port mapped to host port 18208) |
| File System: `DockerAppData/plainkit-opennamu/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-opennamu/`:

- `data -> /data (SQLite database data.db with the pages, history, uploaded files and users, search indexes and runtime state)`
- `login -> /login (admin-password.txt with the owner user name and password)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
openNAMU keeps everything in its SQLite database data.db in data/: the pages with their full edit history (edits without an account are recorded with the IP address of the writer), uploaded files, discussions, board posts, votes and calendar entries, and the user accounts with their settings, sha3 password hashes, two-factor secrets and the IP address and browser of each sign-in. Search indexes and runtime state are in data/data/. Sessions are kept in memory only. The server connects to no other host (checked): the binary updater, the external link checker, mail and the AI helpers are off until you set them up. In the browser, every page loads scripts and styles from cdn.jsdelivr.net, cdnjs.cloudflare.com, code.iconify.design and api.iconify.design and the X (Twitter) widget script from platform.twitter.com.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-sign-in](screenshots/01-sign-in.png)
![02-front-page](screenshots/02-front-page.png)
![03-page](screenshots/03-page.png)
![04-edit](screenshots/04-edit.png)
![05-recent-changes](screenshots/05-recent-changes.png)
![06-admin](screenshots/06-admin.png)
