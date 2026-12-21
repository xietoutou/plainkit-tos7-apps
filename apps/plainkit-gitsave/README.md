# GitSave for TerraMaster TOS 7

Docker app package of [GitSave](https://github.com/TimWitzdam/GitSave) for the TOS 7 App Center.
Upstream project: https://github.com/TimWitzdam/GitSave (Apache-2.0 license). Images: `timwitzdam/gitsave:1.4.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a branch graph and a download tray). It is not a GitSave logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: GitSave, Apache-2.0 license, source code at https://github.com/TimWitzdam/GitSave.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18218` | Web UI access (container port mapped to host port 18218) |
| File System: `DockerAppData/plainkit-gitsave/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-gitsave/`:

- `data -> /app/data (GitSave.db: accounts, schedules, encrypted access tokens, history, logs: GitSave's logs, .plainkit: marker of the last applied login file)`
- `backups -> /app/backups (one folder per schedule, a mirror copy of the repository per run)`
- `secrets -> /secrets (encryption_secret and jwt_base, generated on first start, owner-only)`
- `login -> /login (admin-password.txt with the account name and password)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
GitSave keeps its data in data/GitSave.db: accounts (name, bcrypt password hash), schedules with the repository addresses, access tokens for private repositories (encrypted with secrets/encryption_secret), backup history and storage settings. data/logs holds GitSave's info and error logs (schedules and backup results). The backups in backups/ are full copies of the repositories. secrets/ holds the encryption key and the base key for sign-ins, owner-only, and login/ the account name and password. GitSave connects only to the Git servers of the repositories you add. The About page under Settings asks api.github.com from the browser for the newest release. Otherwise the pages load nothing from other hosts (checked).
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-overview](screenshots/01-overview.png)
![02-schedules](screenshots/02-schedules.png)
![03-add-schedule](screenshots/03-add-schedule.png)
![04-history](screenshots/04-history.png)
![05-settings](screenshots/05-settings.png)
![06-signin](screenshots/06-signin.png)
