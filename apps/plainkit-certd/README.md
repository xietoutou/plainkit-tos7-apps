# Certd for TerraMaster TOS 7

Docker app package of [Certd](https://github.com/certd/certd) for the TOS 7 App Center.
Upstream project: https://github.com/certd/certd (AGPL-3.0 license). Images: `greper/certd:1.48.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a certificate with a renewal arrow). It is not the Certd logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Certd, AGPL-3.0 license, source code at https://github.com/certd/certd.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18189` | Web UI access (container port mapped to host port 18189) |
| File System: `DockerAppData/plainkit-certd/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-certd/`:

- `data -> /app/data (SQLite database, certificate files, .runtime-deps with downloaded cloud SDKs, .plainkit with the applied-password marker)`
- `logs -> /app/logs (application and audit logs)`
- `login -> /login (admin-password.txt, the sign-in of the administrator admin)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Certd keeps pipelines, run history, certificates, users and the access keys you enter (stored encrypted) in the SQLite database and files in data, the applied-password marker in data/.plainkit, and its logs in logs. Certd contacts the certificate authorities, DNS providers and deployment targets you configure when pipelines run, and the websites you add to the certificate monitor. When a plugin first needs a cloud SDK, Certd downloads it from the npm registry (registry.npmmirror.com or registry.npmjs.org) into data/.runtime-deps. While the web interface is open, Certd asks app.handfree.work for a product notice and api.atomgit.com for the latest Certd release (plain downloads, nothing about you is sent), and the browser loads icons from api.iconify.design. The Sync Plugin Market button contacts api.handfree.work, and the robot button at the bottom right opens the online help assistant of the Certd project (weknora.handfree.work).
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-sign-in](screenshots/01-sign-in.png)
![02-pipeline](screenshots/02-pipeline.png)
![03-certificate-step](screenshots/03-certificate-step.png)
![04-deploy-plugins](screenshots/04-deploy-plugins.png)
