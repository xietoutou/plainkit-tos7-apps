# Diarum for TerraMaster TOS 7

Docker app package of [Diarum](https://github.com/songtianlun/diarum) for the TOS 7 App Center.
Upstream project: https://github.com/songtianlun/diarum (Apache-2.0 license). Images: `songtianlun/diarum:v0.10.5`, `nginxinc/nginx-unprivileged:1.31.7-alpine3.24` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (an open notebook with lines and a pencil). It is not the Diarum logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Diarum, Apache-2.0 license, source code at https://github.com/songtianlun/diarum.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18172` | Web UI access (container port mapped to host port 18172) |
| File System: `DockerAppData/plainkit-diarum/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-diarum/`:

- `data -> /app/data (diarum.db with users, entries, versions, settings, AI conversations and the token signing key, storage/media with uploaded photos and files, vectors, visits/visits.db, logs/system-audit)`
- `login -> /login (admin-password.txt, the first password of the admin account)`
- `config -> /config (registration.txt, on or off for sign-up)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Diarum keeps everything on the NAS in SQLite and files: users with their email addresses and password hashes, diary entries with mood and weather, saved versions, photos and files, Days, settings (including keys you enter for AI, S3 or Chevereto), AI conversations and search vectors, and an audit log of API calls with the user, IP address and browser (kept 3 days by default). Visitor statistics of entries are off until an administrator turns them on. The upstream pages load Google Analytics and the developer's Plausible counter, the package removes both from every page, so no visit data leaves the NAS. Data goes out only to services you set up: entry text to your AI provider for the assistant and its search vectors, images to your Chevereto host, archives and backups to your S3 storage. Exporting an entry as a picture fetches its external images through the server. China mainland holiday data is downloaded from cdn.jsdelivr.net only if an administrator turns holidays on.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-sign-in](screenshots/01-sign-in.png)
![02-diary](screenshots/02-diary.png)
![03-search](screenshots/03-search.png)
![04-admin](screenshots/04-admin.png)
