# Ultimate CA Manager for TerraMaster TOS 7

Docker app package of [Ultimate CA Manager](https://github.com/NeySlim/ultimate-ca-manager) for the TOS 7 App Center.
Upstream project: https://github.com/NeySlim/ultimate-ca-manager (AGPL-3.0 license). Images: `neyslim/ultimate-ca-manager:3.9` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a certificate with a seal and ribbons). It is not the UCM logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Ultimate CA Manager, AGPL-3.0 license, source code at https://github.com/NeySlim/ultimate-ca-manager.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18197` | Web UI access (container port mapped to host port 18197) |
| Network: Port `18198` | Plain HTTP endpoints for devices: certificate revocation lists (CRL), the OCSP responder and the CA certificates (container port 18198, the same number inside so issued certificates point to it). |
| File System: `DockerAppData/plainkit-ultimate-ca-manager/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-ultimate-ca-manager/`:

- `data -> /opt/ucm/data (ucm.db with CAs, certificates, encrypted private keys, users and the audit log, CRLs, backups, SoftHSM tokens, ucm.log, the self-signed HTTPS certificate, all owner-only)`
- `config -> /etc/ucm (master.key that encrypts the private keys, secret.key for the sessions, audit-chain.keys, plainkit-db-encryption.key for stored integration secrets)`
- `login -> /login (admin-password.txt with the administrator username and password)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
UCM keeps its SQLite database in data/ucm.db (CAs, certificates, private keys encrypted with config/master.key, users, settings and an audit log of sign-ins and changes with the client address), together with CRLs, backups, SoftHSM tokens and its log ucm.log, all owner-only. config holds master.key, secret.key (signs the sessions), audit-chain.keys and plainkit-db-encryption.key (encrypts SMTP, LDAP, SSO, webhook and deploy credentials stored in the database). login holds the administrator username and password. Its scheduler asks api.github.com about once a day for the latest UCM release (no account data is sent, GitHub sees the address of the NAS), this check cannot be turned off and an update is only shown, never installed. Other connections are made only for features you set up, such as ACME accounts and DNS providers, e-mail, LDAP, SSO, webhooks, certificate transparency logs or deployment targets. The web interface loads nothing from other sites, a note in it links to the author's Ko-fi page.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-sign-in](screenshots/01-sign-in.png)
![02-dashboard](screenshots/02-dashboard.png)
![03-authorities](screenshots/03-authorities.png)
![04-certificate](screenshots/04-certificate.png)
![05-crl-ocsp](screenshots/05-crl-ocsp.png)
![06-settings](screenshots/06-settings.png)
