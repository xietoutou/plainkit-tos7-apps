# It's MyTabs for TerraMaster TOS 7

Docker app package of [It's MyTabs](https://github.com/louislam/its-mytabs) for the TOS 7 App Center.
Upstream project: https://github.com/louislam/its-mytabs (MIT license). Images: `louislam/its-mytabs:1.8.0`, `nginxinc/nginx-unprivileged:1.31.7-alpine3.24` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (tab lines with fret marks, a play cursor and a pick). It is not the It's MyTabs logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: It's MyTabs, MIT license, source code at https://github.com/louislam/its-mytabs.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18174` | Web UI access (container port mapped to host port 18174) |
| File System: `DockerAppData/plainkit-its-mytabs/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-its-mytabs/`:

- `data -> /app/data (config.db with the account, sessions and settings, config.json with the sign-in secret, tabs with tab files, audio files and sync points, the optional AI model and onnxruntime)`
- `cache -> /cache (deno-<version>, the Deno package cache of the app version with its lock file)`
- `login -> /login (admin-password.txt, the sign-in of the account)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
It's MyTabs keeps everything on the NAS: the account (email, name, password hash, sessions) and the player settings in SQLite (data/config.db), the sign-in secret in data/config.json, and every tab with its file, audio files, YouTube links and sync points in data/tabs (deleted tabs are moved to data/tabs/deleted). A tab marked Share to public can be opened with its link by anyone who can reach the NAS. Data goes out only for features you use: a YouTube video added to a tab is played by the YouTube player from youtube.com in your browser, and the optional AI tool to separate or mute instruments downloads onnxruntime from registry.npmjs.org and its model from huggingface.co into data, the audio is processed on the NAS. On the first start of each app version the image fetches a few JavaScript packages it needs from registry.npmjs.org (no user data), later starts work offline. Nothing else is sent out.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-sign-in](screenshots/01-sign-in.png)
![02-tabs](screenshots/02-tabs.png)
![03-player](screenshots/03-player.png)
![04-audio-files](screenshots/04-audio-files.png)
