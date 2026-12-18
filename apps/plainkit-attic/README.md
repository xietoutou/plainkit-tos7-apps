# Attic for TerraMaster TOS 7

Docker app package of [Attic](https://github.com/lmmendes/attic) for the TOS 7 App Center.
Upstream project: https://github.com/lmmendes/attic (MIT license). Images: `lmmendes/attic:2.8.1`, `postgres:17.12-alpine3.25`, `alpine:3.25.0`, `nginxinc/nginx-unprivileged:1.31.7-alpine3.24` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a house with shelves, boxes and a label tag). It is not the Attic logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Attic, MIT license, source code at https://github.com/lmmendes/attic.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18173` | Web UI access (container port mapped to host port 18173) |
| File System: `DockerAppData/plainkit-attic/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-attic/`:

- `db -> /var/lib/postgresql/data (PostgreSQL database with users, inventory, settings, sessions and API keys)`
- `uploads -> /data/uploads (uploaded photos, invoices and manuals)`
- `secrets -> /secrets (generated database password, session secret and first admin password)`
- `login -> /login (admin-password.txt, the sign-in of the admin account)`
- `config -> /config (api-keys.txt, optional keys for the import sources)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Attic keeps everything on the NAS: users with their email addresses and password hashes, the inventory in PostgreSQL (items, locations, categories, custom fields, conditions, prices, warranties, collections, saved filters, API keys as hashes and sessions) and uploaded photos and files in uploads. Upstream serves uploaded files to anyone who knows their address and lists the upload folders, the package lets only signed-in users or API keys open files and refuses folder listings. Single sign-on, S3 storage and anonymous mode are off. Data goes out only when you use an import: the search text goes to Google Books, TMDB, BoardGameGeek, IGDB or Rebrickable and the cover is downloaded from them, with the key you set for that source. The API documentation page at /api/docs loads its viewer from unpkg.com. Nothing else is sent out.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-sign-in](screenshots/01-sign-in.png)
![02-dashboard](screenshots/02-dashboard.png)
![03-assets](screenshots/03-assets.png)
![04-asset](screenshots/04-asset.png)
