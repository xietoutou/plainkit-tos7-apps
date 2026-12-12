# SolidInvoice for TerraMaster TOS 7

Docker app package of [SolidInvoice](https://github.com/SolidInvoice/SolidInvoice) for the TOS 7 App Center.
Upstream project: https://github.com/SolidInvoice/SolidInvoice (MIT license). Images: `solidinvoice/solidinvoice:3.1.4` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a receipt with a coin). It is not the SolidInvoice logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: SolidInvoice, MIT license, source code at https://github.com/SolidInvoice/SolidInvoice.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18137` | Web UI access (container port mapped to host port 18137) |
| File System: `DockerAppData/plainkit-solidinvoice/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-solidinvoice/`:

- `data -> /etc/solidinvoice (SQLite database in db, the encrypted settings and their key, OAuth keys)`
- `cache -> /cache (the program unpacked by the binary, about 350 MB, recreated when missing)`
- `login -> /login (first password, generated on the first start, and the place for the reset-admin-password file)`

No files are written outside the application data root.

## Screenshots

![01-dashboard](screenshots/01-dashboard.png)
![02-invoice](screenshots/02-invoice.png)
![03-invoices](screenshots/03-invoices.png)
