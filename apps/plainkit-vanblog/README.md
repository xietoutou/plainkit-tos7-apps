# VanBlog for TerraMaster TOS 7

Docker app package of [VanBlog](https://github.com/Mereithhh/vanblog) for the TOS 7 App Center.
Upstream project: https://github.com/Mereithhh/vanblog (GPL-3.0 license). Images: `mereith/van-blog:v2.8.2` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a page with lines of text and a pen). It is not the VanBlog logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: VanBlog, GPL-3.0 license, source code at https://github.com/Mereithhh/vanblog.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18191` | Web UI access (container port mapped to host port 18191) |
| File System: `DockerAppData/plainkit-vanblog/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-vanblog/`:

- `data -> /app/data (the SQLite database vanblog.db, ota for updates over the air, unused here, and .plainkit with the checksum of the applied credentials)`
- `static -> /app/static (uploaded images and files)`
- `log -> /var/log (VanBlog and Caddy logs and restore.key, the upstream restore key)`
- `login -> /login (admin-password.txt, user and password of the administrator)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
VanBlog keeps posts, drafts and their earlier versions, pages, comments, settings, users, visitor statistics and sign-in logs in an SQLite database in data, uploaded images and files in static and its logs in log. login holds the user and password of the administrator. The server asks api.mereith.com for the latest VanBlog version at start and at most once an hour while the admin is used (updates over the air are off in this package). For the sign-in log it looks up the location of the IP address of each sign-in attempt at cip.cc (addresses with 127.0, 192.168 or 10.7 in them are skipped). The browsers of readers load comment avatars from cravatar.cn (changeable in the settings) and QQ avatars from q1.qlogo.cn. The RSS feed refers to style sheets on cdnjs.cloudflare.com and cdn.jsdelivr.net. Only when you set them up: uploads go to an S3 storage or to an image host through PicGo instead of the NAS, the AI writing helper sends the text you work on to the AI service you set, the search engine plugin reports new posts to api.indexnow.org or the address you set, webhook alerts go to the address you set, and the GitHub notes import reads the repository you set from api.github.com and raw.githubusercontent.com.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-sign-in](screenshots/01-sign-in.png)
![02-overview](screenshots/02-overview.png)
![03-editor](screenshots/03-editor.png)
![04-blog](screenshots/04-blog.png)
