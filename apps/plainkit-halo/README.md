# Halo for TerraMaster TOS 7

Docker app package of [Halo](https://github.com/halo-dev/halo) for the TOS 7 App Center.
Upstream project: https://github.com/halo-dev/halo (GPL-3.0 license). Images: `halohub/halo:2.27.4`, `postgres:16.16-alpine3.25`, `alpine:3.25.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon is the upstream Halo app icon (a white H on blue, ui/src/assets/logo-64x64.png), rebuilt as a plain vector SVG from the H of the upstream logo.svg and its gradient colours.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Halo, GPL-3.0 license, source code at https://github.com/halo-dev/halo.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18090` | Web UI access (container port mapped to host port 18090) |
| File System: `DockerAppData/plainkit-halo/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-halo/`:

- `halo -> /data (Halo work folder: attachments, themes, plugins, backups, search index, logs and keys)`
- `db -> /var/lib/postgresql/data (PostgreSQL database with posts, pages, comments, users and settings)`
- `secrets -> /secrets (random database password, created on first start, owner-only)`

No files are written outside the application data root.

## Screenshots

![01-setup](screenshots/01-setup.png)
![02-console](screenshots/02-console.png)
![03-posts](screenshots/03-posts.png)
![04-site](screenshots/04-site.png)
![05-post](screenshots/05-post.png)
![06-backup](screenshots/06-backup.png)
