# JusttPrint for TerraMaster TOS 7

Docker app package of [JusttPrint](https://github.com/ngolston/JusttPrint) for the TOS 7 App Center.
Upstream project: https://github.com/ngolston/JusttPrint (MIT license). Images: `ace2123/justtprint:10.22.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a 3D printer nozzle over a printed part). It is not the JusttPrint logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: JusttPrint, MIT license, source code at https://github.com/ngolston/JusttPrint.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18238` | Web UI access (container port mapped to host port 18238) |
| File System: `DockerAppData/plainkit-justtprint/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-justtprint/`:

- `data -> /data (database, thumbnails, photos, backups, settings, certificates)`
- `models -> /models (your 3D model files, uploads go to models/Uploads)`
- `login -> /login (login.txt with the admin user name and password)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
JusttPrint keeps your model files where you put them (models/) and in data/ the SQLite database (models with their tags, notes, ratings and print history, users with scrypt password hashes, API keys, spools, printers, settings and keys you enter for AI or other services), thumbnails, photos, automatic database backups and certificates. login/ holds the admin user name and password. In this package the update check (api.github.com) and the translation of model names and notes (upstream's default is the free service api.mymemory.translated.net) are turned off on the first start, and the headless Chromium that draws thumbnails is kept from contacting Google servers. The app then contacts no other host. AI services, Printables, Thingiverse, MakerWorld, Bambu Lab printers, Home Assistant, Discord or e-mail alerts, Google translation, Spoolman and SpoolmanDB are contacted only after a user sets them up or asks for them. Share links, when made, open a model without signing in for whoever has the link.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-signin](screenshots/01-signin.png)
![02-home](screenshots/02-home.png)
![03-models](screenshots/03-models.png)
![04-model](screenshots/04-model.png)
![05-page](screenshots/05-page.png)
![06-users](screenshots/06-users.png)
![07-phone](screenshots/07-phone.png)
