# beancount-gs for TerraMaster TOS 7

Docker app package of [beancount-gs](https://github.com/BaoXuebin/beancount-gs) for the TOS 7 App Center.
Upstream project: https://github.com/BaoXuebin/beancount-gs (MIT license). Images: `xdbin/beancount-gs:1.2.3` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (an open ledger book with a coin and a rising bar chart). It is not the beancount-gs logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: beancount-gs, MIT license, source code at https://github.com/BaoXuebin/beancount-gs.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18196` | Web UI access (container port mapped to host port 18196) |
| File System: `DockerAppData/plainkit-beancount-gs/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-beancount-gs/`:

- `ledgers -> /data/beancount (one folder per ledger with its .bean files and a bak folder, ledger_config.json with the list of ledgers, all owner-only)`
- `config -> /app/config (config.json with the server settings, white_list.json with the allowed ledger names)`
- `icons -> /app/public/icons (account icons, the default icons are copied in at every start)`
- `logs -> /app/logs (gin.log, the request log of the current run)`
- `login -> /login (admin-password.txt with the ledger name and secret)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
beancount-gs keeps each ledger as Beancount text files in ledgers/<ledger id> (owner-only), with copies of changed files in its bak folder, and the list of ledgers with their names and settings in ledgers/ledger_config.json. config holds the server settings and the allowed ledger names, icons the account icons, logs/gin.log the request log of the current run (time, status, client address, method and path), login the ledger name and secret. The ledger id is the SHA-1 of name and secret: it is the sign-in token kept by the browser and also the folder name, and the container log shows the folder paths. beancount-gs contacts no other site, prices of other currencies and investments are entered by hand. In the browser, the header of every page loads a GitHub star badge from img.shields.io. Links to GitHub and to the documentation on yuque.com open only when you click them.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-sign-in](screenshots/01-sign-in.png)
![02-month](screenshots/02-month.png)
![03-new-entry](screenshots/03-new-entry.png)
![04-accounts](screenshots/04-accounts.png)
![05-stats](screenshots/05-stats.png)
![06-calendar](screenshots/06-calendar.png)
