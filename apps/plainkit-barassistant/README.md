# Bar Assistant for TerraMaster TOS 7

Docker app package of [Bar Assistant](https://github.com/karlomikus/bar-assistant) for the TOS 7 App Center.
Upstream project: https://github.com/karlomikus/bar-assistant (MIT license). Images: `barassistant/server:6.16.0`, `barassistant/salt-rim:5.14.0`, `getmeili/meilisearch:v1.60.1`, `busybox:1.37.0-musl` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a cocktail glass with an olive). It is not the Bar Assistant logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Bar Assistant, MIT license, source code at https://github.com/karlomikus/bar-assistant.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18130` | Web UI access (container port mapped to host port 18130) |
| File System: `DockerAppData/plainkit-barassistant/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-barassistant/`:

- `storage -> /var/www/cocktails/storage (Laravel storage: cache and sessions)`
- `storage/bar-assistant -> /var/www/cocktails/storage/bar-assistant (SQLite database, uploaded photos, the starter recipe photos)`
- `storage/bar-assistant/uploads, storage/bar-assistant/catalog -> /srv/uploads, /srv/catalog (the same photos, served read-only by the web server)`
- `meili -> /meili_data (Meilisearch search index)`
- `secrets -> /secrets (application key, search master key and the first account password, generated on first start, owner-only)`
- `login -> /login (first password of admin@barassistant.local, and the place for the reset-admin-password and allow-registration files)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-bar](screenshots/01-bar.png)
![02-cocktails](screenshots/02-cocktails.png)
![03-recipe](screenshots/03-recipe.png)
![04-ingredients](screenshots/04-ingredients.png)
