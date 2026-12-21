# django-ca for TerraMaster TOS 7

Docker app package of [django-ca](https://github.com/mathiasertl/django-ca) for the TOS 7 App Center.
Upstream project: https://github.com/mathiasertl/django-ca (GPL-3.0 license). Images: `mathiasertl/django-ca:3.2.0-alpine`, `nginxinc/nginx-unprivileged:1.31.7-alpine3.24` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a certificate with a seal). It is not a django-ca logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: django-ca, GPL-3.0 license, source code at https://github.com/mathiasertl/django-ca.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18220` | Web UI access (container port mapped to host port 18220) |
| File System: `DockerAppData/plainkit-django-ca/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-django-ca/`:

- `data -> /var/lib/django-ca (db.sqlite3, certs: the CA's private key and the OCSP key, .plainkit: marker of the last applied login file)`
- `static -> /usr/share/django-ca/static (style sheets and scripts of the admin pages, copied from the image at every start)`
- `secrets -> /secrets (secret_key, generated on first start, owner-only)`
- `login -> /login (admin-password.txt with the superuser name and password)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
django-ca keeps its data in data/: db.sqlite3 (accounts with password hashes, CAs and certificates with their names, IP addresses and dates, revocations, sessions) and certs/ (the CA's private key and the key for OCSP answers, unencrypted, owner-only). secrets/secret_key signs sessions. login/ holds the superuser name and password. static/ holds only the style sheets and scripts of the admin pages. The private keys of certificates stay on your devices: only CSRs are pasted in. django-ca makes no connections, and the pages load nothing from other hosts (checked).
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-certificates](screenshots/01-certificates.png)
![02-add-certificate](screenshots/02-add-certificate.png)
![03-certificate](screenshots/03-certificate.png)
![04-root-ca](screenshots/04-root-ca.png)
![05-revoke](screenshots/05-revoke.png)
![06-signin](screenshots/06-signin.png)
