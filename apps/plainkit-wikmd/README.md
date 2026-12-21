# wikmd for TerraMaster TOS 7

Docker app package of [wikmd](https://github.com/Linbreux/wikmd) for the TOS 7 App Center.
Upstream project: https://github.com/Linbreux/wikmd (MIT license). Images: `linbreux/wikmd:v1.10.7` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (an open book and a pencil). It is not the wikmd logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: wikmd, MIT license, source code at https://github.com/Linbreux/wikmd.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18228` | Web UI access (container port mapped to host port 18228) |
| File System: `DockerAppData/plainkit-wikmd/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-wikmd/`:

- `wiki -> /wiki (pages as Markdown files, pictures in img/, git history)`
- `webdeps -> /webdeps (web libraries downloaded once at the first start)`
- `login -> /login (edit-password.txt with the edit password)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
wikmd keeps the pages as Markdown files in wiki/, with the uploaded pictures in wiki/img/ and the git history of every change in wiki/.git (commits signed wikmd, no personal data). webdeps/ holds the web libraries downloaded once at the first start (Bootstrap, jQuery, CodeMirror, Mermaid and others) from cdn.jsdelivr.net, cdnjs.cloudflare.com, unpkg.com and fonts.gstatic.com. login/ holds the edit password. Sessions are kept in memory only. wikmd connects nowhere else (syncing with a remote git repository is off) and the pages load nothing from other hosts.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-page](screenshots/01-page.png)
![02-diagram](screenshots/02-diagram.png)
![03-list](screenshots/03-list.png)
![04-search](screenshots/04-search.png)
![05-graph](screenshots/05-graph.png)
![06-editor](screenshots/06-editor.png)
![07-new-page](screenshots/07-new-page.png)
