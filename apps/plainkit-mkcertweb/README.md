# mkcert Web UI for TerraMaster TOS 7

Docker app package of [mkcert Web UI](https://github.com/jeffcaldwellca/mkcertWeb) for the TOS 7 App Center.
Upstream project: https://github.com/jeffcaldwellca/mkcertWeb (GPL-3.0 license). Images: `jeffcaldwellca/mkcertweb:5.0.1`, `nginxinc/nginx-unprivileged:1.31.7-alpine3.24` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a certificate with a padlock seal). It is not a logo of mkcert or mkcert Web UI.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: mkcert Web UI, GPL-3.0 license, source code at https://github.com/jeffcaldwellca/mkcertWeb.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18184` | Web UI access (container port mapped to host port 18184) |
| File System: `DockerAppData/plainkit-mkcertweb/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-mkcertweb/`:

- `certificates -> /app/certificates (certificates and keys made or uploaded here)`
- `data -> /app/data (the app's own records)`
- `config -> /app/config (settings.json, written by the Settings page)`
- `ca -> /home/nodejs/.local/share/mkcert (rootCA.pem and rootCA-key.pem, the root CA of this install)`
- `login -> /login (admin-password.txt, the sign-in of the administrator)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
mkcert Web UI keeps everything on the NAS: the certificates and keys it makes or that are uploaded in certificates, the root CA and its private key in ca, the settings in config (settings.json, including SMTP, ntfy and webhook secrets when they are entered), its own records in data. The web pages load nothing from other sites. The app contacts other servers only for what is set up in Settings: the SMTP server, ntfy server or webhook address for expiry alerts, and an OpenID Connect provider for single sign-on.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-sign-in](screenshots/01-sign-in.png)
![02-certificates](screenshots/02-certificates.png)
![03-root-ca](screenshots/03-root-ca.png)
![04-certificate-files](screenshots/04-certificate-files.png)
