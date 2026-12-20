# BBS-GO for TerraMaster TOS 7

Docker app package of [BBS-GO](https://github.com/mlogclub/bbs-go) for the TOS 7 App Center.
Upstream project: https://github.com/mlogclub/bbs-go (GPL-3.0 license). Images: `mlogclub/bbs-go:4.4.10` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (two speech bubbles with a question mark). It is not the BBS-GO logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: bbs-go, GPL-3.0 license, source code at https://github.com/mlogclub/bbs-go.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18211` | Web UI access (container port mapped to host port 18211) |
| File System: `DockerAppData/plainkit-bbs-go/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-bbs-go/`:

- `data -> /app/data (working folder: bbs-go.yaml, the SQLite database bbs-go.db, the search index and uploads in res/uploads)`
- `logs -> /app/logs (bbs-go.log)`
- `login -> /login (admin-password.txt with the Owner user name and password)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
BBS-GO keeps everything in data/: the SQLite database bbs-go.db with the user accounts (user name, nickname, optional e-mail, bcrypt password hashes, sign-in tokens), roles, topics, articles, comments, likes, favorites, follows, points and messages, the IP address and region recorded with each post, the site settings (including SMTP and sign-in provider settings when entered), the search index and uploaded files in data/res/uploads. logs/ holds bbs-go.log, and the container log lists each request with the client IP address. On the first start the server downloads the ip2region IP-to-region database from github.com into data/res/uploads, after that it makes no outbound connections unless an owner configures SMTP, cloud storage or third-party sign-in. The pages load nothing from other hosts (checked).
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-topics](screenshots/01-topics.png)
![02-topic](screenshots/02-topic.png)
![03-dashboard](screenshots/03-dashboard.png)
![04-users](screenshots/04-users.png)
![05-settings](screenshots/05-settings.png)
![06-signin](screenshots/06-signin.png)
