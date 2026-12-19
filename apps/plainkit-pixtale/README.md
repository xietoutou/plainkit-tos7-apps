# Pixtale for TerraMaster TOS 7

Docker app package of [Pixtale](https://github.com/aslost/pixtale) for the TOS 7 App Center.
Upstream project: https://github.com/aslost/pixtale (AGPL-3.0 license). Images: `aslost/pixtale:2.2.2`, `busybox:1.37.0-musl` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (stacked photo frames with a mountain and a sun). It is not the Pixtale logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Pixtale, AGPL-3.0 license, source code at https://github.com/aslost/pixtale.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18203` | Web UI access (container port mapped to host port 18203) |
| File System: `DockerAppData/plainkit-pixtale/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-pixtale/`:

- `data -> /app/data (SQLite database, photos and videos, thumbnails and previews)`
- `secrets -> /secrets (the key that signs the sign-in tokens, generated on the first start, owner-only)`
- `login -> /login (admin-password.txt with the admin user name and password)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Pixtale keeps a SQLite database in data/: user names and password hashes (salted SHA-256, the upstream scheme), sign-in sessions, settings, albums and, for each photo, its file name, size, date and EXIF details, which can include the place where it was taken. The photos and videos, their thumbnails and previews are stored in data/ (or in an object storage the admin adds). Nothing is sent to the developers and no outside requests were seen. The user menu has a link to the online documentation, opened only when clicked. Next.js telemetry is turned off. Photos in an album made public can be opened without signing in, with their EXIF and location details.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-sign-in](screenshots/01-sign-in.png)
![02-photos](screenshots/02-photos.png)
![03-albums](screenshots/03-albums.png)
![04-album](screenshots/04-album.png)
![05-favorites](screenshots/05-favorites.png)
![06-overview](screenshots/06-overview.png)
![07-storage](screenshots/07-storage.png)
![08-users](screenshots/08-users.png)
![09-settings](screenshots/09-settings.png)
