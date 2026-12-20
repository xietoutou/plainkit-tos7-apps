# Goploy for TerraMaster TOS 7

Docker app package of [Goploy](https://github.com/zhenorzz/goploy) for the TOS 7 App Center.
Upstream project: https://github.com/zhenorzz/goploy (GPL-3.0 license). Images: `zhenorzz/goploy:v1.19.1`, `mysql:8.4.13`, `alpine:3.25.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a paper plane flying to a stack of servers). It is not the Goploy logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: goploy, GPL-3.0 license, source code at https://github.com/zhenorzz/goploy.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18214` | Web UI access (container port mapped to host port 18214) |
| File System: `DockerAppData/plainkit-goploy/` | Runtime data storage |
| User: `1000:1000` (non-root); `plainkit-goploy` starts as root only to add uid 1000 to `/etc/passwd` (the ssh client used for rsync and git needs it), then switches to `1000:1000` (capabilities SETUID and SETGID only, no-new-privileges) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-goploy/`:

- `db -> /var/lib/mysql (MySQL database with projects, servers, users, logs)`
- `data -> /data (goploy.toml settings, repository: checked-out projects, build output, terminal recordings, home/.ssh: key pair for the servers, .plainkit: marker of the last applied login file)`
- `secrets -> /secrets (database passwords, generated on first start, owner-only)`
- `login -> /login (admin-password.txt with the admin password)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Goploy keeps its data in the MySQL database in db/: projects (repository URLs, branches, scripts), servers (host, port, user, key path and, when entered, SSH passwords), users (account, name, bcrypt password hashes, API keys), namespaces and roles, publish logs, login logs (account, IP address, browser), operation logs, SFTP and terminal logs, monitors and cron jobs. data/ holds goploy.toml (settings, database password, owner-only), repository/ (checked-out projects, build output and recordings of web terminal sessions) and home/.ssh (the key pair Goploy uses for your servers). secrets/ holds the database passwords, login/ the admin password. Goploy connects only to the repositories, servers and notification addresses you set up. Its update check at start is pointed to the container itself, and the pages load nothing from other hosts (checked).
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-deploy](screenshots/01-deploy.png)
![02-deploy-detail](screenshots/02-deploy-detail.png)
![03-terminal](screenshots/03-terminal.png)
![04-projects](screenshots/04-projects.png)
![05-members](screenshots/05-members.png)
![06-signin](screenshots/06-signin.png)
