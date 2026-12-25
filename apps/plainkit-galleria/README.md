# Galleria for TerraMaster TOS 7

Docker app package of [Galleria](https://github.com/BuiltByTed/Galleria) for the TOS 7 App Center.
Upstream project: https://github.com/BuiltByTed/Galleria (GPL-3.0 license). Images: `tedcharles/galleria:v1.3.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (two photo prints). It is not the Galleria logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Galleria, GPL-3.0 license, source code at https://github.com/BuiltByTed/Galleria.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18246` | Web UI access (container port mapped to host port 18246) |
| File System: `DockerAppData/plainkit-galleria/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-galleria/`:

- `data -> /data (gallery.db, config.json, photos/, optimized/, video/, GeoLite2-City.mmdb)`
- `config -> /config (login.txt with the first administrator, address.txt with the optional site address)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Galleria keeps in data/: gallery.db (SQLite: accounts with bcrypt password hashes, TOTP secrets and passkeys, sessions, invitations, share links, album settings and view counts, and sign-in attempts with IP addresses), config.json (settings, including an OpenAI key, SMTP password or Google client secret if you add them), photos/ (your originals with their EXIF data, which can include a GPS position), optimized/ and video/ (generated images and HLS videos). config/login.txt holds the first password in plain text (600). Once installed, Galleria downloads the free IP location database from download.db-ip.com (about 120 MB, kept as GeoLite2-City.mmdb) to show where sign-ins came from, the lookups stay on the NAS. The install report to galleria.website is turned off in this package. Only if you set them up does it contact api.openai.com (it sends photos to get titles), your SMTP server, Google (sign-in) and push services. In the browser the Users page loads avatar pictures from gravatar.com (it sends a hash of each e-mail address) and the visitor map in the admin pages loads map tiles from basemaps.cartocdn.com. In the test the container made no other connections.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-home](screenshots/01-home.png)
![02-album](screenshots/02-album.png)
![03-photo](screenshots/03-photo.png)
![04-video](screenshots/04-video.png)
![05-manage](screenshots/05-manage.png)
![06-users](screenshots/06-users.png)
![07-phone](screenshots/07-phone.png)
