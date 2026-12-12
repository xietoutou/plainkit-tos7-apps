# ejabberd for TerraMaster TOS 7

Docker app package of [ejabberd](https://github.com/processone/ejabberd) for the TOS 7 App Center.
Upstream project: https://github.com/processone/ejabberd (GPL-2.0-or-later license). Images: `ejabberd/ecs:26.09`, `busybox:1.37.0-musl` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (two chat bubbles). It is not the ejabberd logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: ejabberd, GPL-2.0-or-later license, source code at https://github.com/processone/ejabberd.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18148` | Web UI access (container port mapped to host port 18148) |
| Network: Port `18149` | XMPP client connections from chat apps, STARTTLS required (container port 5222 mapped to host port 18149) |
| File System: `DockerAppData/plainkit-ejabberd/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-ejabberd/`:

- `config -> /config (ejabberd.yml, ejabberdctl.cfg and the self-signed certificate server.pem, written on the first start)`
- `database -> /home/ejabberd/database (Mnesia database with accounts, contact lists, offline messages and the message archive)`
- `logs -> /home/ejabberd/logs (ejabberd.log and error.log)`
- `secrets -> /secrets (Erlang cookie, generated on the first start)`
- `login -> /login (first password of admin@home.arpa, and the place for the reset-admin-password file)`

No files are written outside the application data root.

## Screenshots

![01-users](screenshots/01-users.png)
![02-user](screenshots/02-user.png)
![03-statistics](screenshots/03-statistics.png)
