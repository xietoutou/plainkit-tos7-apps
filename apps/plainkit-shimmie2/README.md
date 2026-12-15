# Shimmie2 for TerraMaster TOS 7

Docker app package of [Shimmie2](https://github.com/shish/shimmie2) for the TOS 7 App Center.
Upstream project: https://github.com/shish/shimmie2 (GPL-2.0-or-later license). Images: `shish2k/shimmie2:2.12` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a stack of pictures with a tag). It is not the Shimmie2 logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Shimmie2, GPL-2.0-or-later license, source code at https://github.com/shish/shimmie2.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18161` | Web UI access (container port mapped to host port 18161) |
| File System: `DockerAppData/plainkit-shimmie2/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-shimmie2/`:

- `data -> /app/data (pictures, thumbnails, SQLite database, configuration and extension list, CSS/JS cache, upload buffers in tmp)`
- `login -> /login (user name and password of the administrator)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Shimmie2 stores the pictures, tags, comments and accounts on the NAS and records the IP address of the uploader of each post. Anyone who can reach the NAS can browse the posts without logging in. It only contacts other servers for features you turn on yourself, such as transloading from a URL.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-login](screenshots/01-login.png)
![02-posts](screenshots/02-posts.png)
![03-post](screenshots/03-post.png)
![04-tag-search](screenshots/04-tag-search.png)
![05-video](screenshots/05-video.png)
![06-upload](screenshots/06-upload.png)
![07-board-config](screenshots/07-board-config.png)
![08-extensions](screenshots/08-extensions.png)
