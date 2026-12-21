# LinOTP for TerraMaster TOS 7

Docker app package of [LinOTP](https://github.com/LinOTP/LinOTP) for the TOS 7 App Center.
Upstream project: https://github.com/LinOTP/LinOTP (AGPL-3.0 license). Images: `linotp/linotp:4.0.1` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a shield with a code field and a check mark). It is not the LinOTP logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: LinOTP, AGPL-3.0 license, source code at https://github.com/LinOTP/LinOTP.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18219` | Web UI access (container port mapped to host port 18219) |
| File System: `DockerAppData/plainkit-linotp/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-linotp/`:

- `data -> /data (linotp.db, linotp.db_audit, encKey: the key that decrypts token secrets, audit-private.pem and audit-public.pem: the audit signing keys, .plainkit: marker of the last applied login file)`
- `users -> /users (read-only, user lists in passwd format for a Flatfile user source)`
- `login -> /login (admin-password.txt with the administrator name and password)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
LinOTP keeps its data in data/: linotp.db (settings, user sources and their connection settings, realms, policies, tokens with their secrets encrypted with data/encKey, PINs as hashes), linotp.db_audit (the audit trail: time, action, admin or user name, token serial, client address, signed with data/audit-private.pem). User lists you put into users/ are read only. login/ holds the administrator name and password. LinOTP connects only to the LDAP, SQL, mail, SMS, RADIUS or other servers you set up in it, and the web console loads nothing from other hosts (checked). The Help menu links to linotp.org.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-tokens](screenshots/01-tokens.png)
![02-enroll-qr](screenshots/02-enroll-qr.png)
![03-users](screenshots/03-users.png)
![04-user-sources](screenshots/04-user-sources.png)
![05-audit-trail](screenshots/05-audit-trail.png)
![06-signin](screenshots/06-signin.png)
