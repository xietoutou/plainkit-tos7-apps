# Dolibarr for TerraMaster TOS 7

Docker app package of [Dolibarr](https://github.com/Dolibarr/dolibarr) for the TOS 7 App Center.
Upstream project: https://github.com/Dolibarr/dolibarr (GPL-3.0-or-later license). Images: `dolibarr/dolibarr:23.0.4-php8.4`, `mariadb:11.8.10-noble`, `alpine:3.25.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a document with a bar chart). It is not the Dolibarr logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Dolibarr, GPL-3.0-or-later license, source code at https://github.com/Dolibarr/dolibarr.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18122` | Web UI access (container port mapped to host port 18122) |
| File System: `DockerAppData/plainkit-dolibarr/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-dolibarr/`:

- `documents -> /var/www/documents (generated PDFs, attached files, document templates, install lock)`
- `db -> /var/lib/mysql (MariaDB database: third parties, products, invoices, users and settings)`
- `conf -> /var/www/html/conf (conf.php written on first start, optional site-url.txt)`
- `custom -> /var/www/html/custom (external modules installed from the administration)`
- `secrets -> /secrets (database passwords, instance key and the first administrator password, generated on first start, owner-only)`
- `login -> /login (first password of the administrator admin, and the place for the reset-admin-password file)`

No files are written outside the application data root.

## Screenshots

![01-home](screenshots/01-home.png)
![02-invoice](screenshots/02-invoice.png)
![03-customer](screenshots/03-customer.png)
![04-modules](screenshots/04-modules.png)
