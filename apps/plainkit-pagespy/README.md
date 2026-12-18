# PageSpy for TerraMaster TOS 7

Docker app package of [PageSpy](https://github.com/HuolalaTech/page-spy-web) for the TOS 7 App Center.
Upstream project: https://github.com/HuolalaTech/page-spy-web (MIT license). Images: `huolalatech/page-spy-web:v2.4.10` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a browser window with log lines and a bug under a magnifier). It is not the PageSpy logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: PageSpy, MIT license, source code at https://github.com/HuolalaTech/page-spy-web.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18195` | Web UI access (container port mapped to host port 18195) |
| File System: `DockerAppData/plainkit-pagespy/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-pagespy/`:

- `data -> /data (config.json with the settings and the password, data/data.db SQLite list of offline logs, log with the uploaded offline logs, .plainkit/salt for the key of the sign-in tokens, all owner-only)`
- `login -> /login (admin-password.txt, the password of the debugger)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
PageSpy keeps its settings in data/config.json together with the password (owner-only), the list of offline logs in a SQLite database in data/data and the uploaded log files in data/log, deleted after 30 days and the oldest first above 10 GB. data/.plainkit/salt is part of the key that signs the sign-in tokens, login holds the password. Pages that load the PageSpy script connect to it and pass their console output, network requests, storage contents, page content and device details to the signed-in debugger, live connections are kept in memory only. Offline logs are stored only when a page uploads them. PageSpy itself contacts no other site. In the browser, the header of every page loads a GitHub star badge from img.shields.io, the home page shows avatars of community members from avatars.githubusercontent.com, the documentation pages load version badges from img.shields.io and harmony.blucas.me, and the Browser quick start page embeds a live CodeSandbox example (codesandbox.io, Google Fonts, jsDelivr, Cloudflare) whose sample page connects to the public PageSpy demo server pagespy.jikejishu.com. Links to GitHub, npm and other sites open only when you click them.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-sign-in](screenshots/01-sign-in.png)
![02-connections](screenshots/02-connections.png)
![03-console](screenshots/03-console.png)
![04-network](screenshots/04-network.png)
![05-page](screenshots/05-page.png)
![06-storage](screenshots/06-storage.png)
