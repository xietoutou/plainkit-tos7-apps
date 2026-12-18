# Fast Note Sync for TerraMaster TOS 7

Docker app package of [Fast Note Sync](https://github.com/haierkeys/fast-note-sync-service) for the TOS 7 App Center.
Upstream project: https://github.com/haierkeys/fast-note-sync-service (Apache-2.0 license). Images: `haierkeys/fast-note-sync-service:3.7.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a note page with sync arrows). It is not the Fast Note Sync or Obsidian logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Fast Note Sync, Apache-2.0 license, source code at https://github.com/haierkeys/fast-note-sync-service.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18187` | Web UI access (container port mapped to host port 18187) |
| File System: `DockerAppData/plainkit-fast-note-sync/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-fast-note-sync/`:

- `config -> /fast-note-sync/config (config.yaml with the settings and signing keys)`
- `storage -> /fast-note-sync/storage (SQLite database, attachments, search index, logs, .plainkit marker)`
- `login -> /login (admin-password.txt, the sign-in of the administrator)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Fast Note Sync keeps notes, attachments, note history, shares, tokens and users in the SQLite database and files under storage, and its settings with the signing keys in config. The web pages load nothing from other sites. At start, and when you press Check Now, the app asks api.github.com or cnb.cool for the newest version and the project's supporter list. A short link for a shared note sends the share address to the public sink.cool service, only when you create one. Backups, mirrors and Git pushes go only to storage and repositories that you set up yourself.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-sign-in](screenshots/01-sign-in.png)
![02-vaults](screenshots/02-vaults.png)
![03-notes](screenshots/03-notes.png)
![04-note](screenshots/04-note.png)
