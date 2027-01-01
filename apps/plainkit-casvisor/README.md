# Casvisor for TerraMaster TOS 7

Docker app package of [Casvisor](https://github.com/casvisor/casvisor) for the TOS 7 App Center.
Upstream project: https://github.com/casvisor/casvisor (Apache-2.0 license). Images: `casbin/casvisor:2.1.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a terminal window behind a gate). It is not the Casvisor logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Casvisor, Apache-2.0 license, source code at https://github.com/casvisor/casvisor.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18260` | Web UI access (container port mapped to host port 18260) |
| Network: Port `18261` | SSH gateway for ssh, scp, sftp and VS Code. Sign-in only with a public key that a user added in the web console (or a one-time token from it), no password sign-in. It reaches only the machines the user has permission for. |
| File System: `DockerAppData/plainkit-casvisor/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-casvisor/`:

- `db -> casvisor.db and credential.key (keep the two together)`
- `recordings -> recorded sessions`
- `work -> browser sessions, job files and files in transfer`
- `login -> login.txt with the first admin password`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Casvisor keeps everything on the NAS (files 600, folders 700, uid 1000): db/ holds the SQLite database (users with hashed passwords, machines, permissions, commands that were run, audit log with IP address and browser name) and credential.key, which encrypts the saved passwords and private keys of the machines. recordings/ holds the session recordings, work/ the browser sessions and files in transfer, login/login.txt the first password. Session recording is on by default: tell the people who use it. No telemetry and no update check. The browser loads the Casvisor logo and the flags in the language menu from cdn.casbin.org (the project's own CDN), which sees your IP address; the app works without it. The server connects only to the machines you add and, if you set them up, to cloud accounts, webhooks, mail or syslog servers.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-ssh](screenshots/01-ssh.png)
![02-desktop](screenshots/02-desktop.png)
![03-database](screenshots/03-database.png)
![04-files](screenshots/04-files.png)
![05-replay](screenshots/05-replay.png)
![06-commands](screenshots/06-commands.png)
![07-permissions](screenshots/07-permissions.png)
![08-ssh-keys](screenshots/08-ssh-keys.png)
![09-home](screenshots/09-home.png)
![10-sign-in](screenshots/10-sign-in.png)
