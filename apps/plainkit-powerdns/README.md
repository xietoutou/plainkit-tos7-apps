# Poweradmin for TerraMaster TOS 7

Docker app package of [Poweradmin](https://github.com/poweradmin/poweradmin) for the TOS 7 App Center.
Upstream project: https://github.com/poweradmin/poweradmin (GPL-3.0 license). Images: `poweradmin/poweradmin:4.5.1`, `powerdns/pdns-auth-50:5.0.11`, `busybox:1.37.0-musl` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a globe and a list of records). It is not the Poweradmin or PowerDNS logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Poweradmin, GPL-3.0 license, source code at https://github.com/poweradmin/poweradmin.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18204` | Web UI access (container port mapped to host port 18204) |
| Network: Port `18205` | DNS queries (TCP and UDP) answered by PowerDNS for the zones managed in Poweradmin (container port 5300 mapped to host port 18205) |
| File System: `DockerAppData/plainkit-powerdns/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-powerdns/`:

- `db -> /db (SQLite database with the zones, records, users and settings, read by both Poweradmin and PowerDNS)`
- `secrets -> /secrets (the session key and the first admin password, generated on the first start, owner-only)`
- `login -> /login (admin-password.txt with the admin user name and first password)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Poweradmin and PowerDNS share one SQLite database in db/: the zones and records you enter, Poweradmin user names, full names, e-mail addresses and password hashes (bcrypt), groups and permissions. Sign-in sessions are kept in memory and end when the app restarts. Nothing is sent to the developers: the PowerDNS version check (security poll) is turned off, e-mail is off and no outside requests were seen in the web interface. The DNS server answers anyone who can reach port 18205 for the zones you add, so do not forward that port to the internet unless the zones are meant to be public.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-sign-in](screenshots/01-sign-in.png)
![02-start](screenshots/02-start.png)
![03-zones](screenshots/03-zones.png)
![04-records](screenshots/04-records.png)
![05-add-records](screenshots/05-add-records.png)
![06-reverse-zones](screenshots/06-reverse-zones.png)
![07-add-zone](screenshots/07-add-zone.png)
![08-users](screenshots/08-users.png)
