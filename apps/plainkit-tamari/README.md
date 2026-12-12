# Tamari for TerraMaster TOS 7

Docker app package of [Tamari](https://github.com/alexbates/Tamari) for the TOS 7 App Center.
Upstream project: https://github.com/alexbates/Tamari (GPL-3.0 license). Images: `alexbates/tamari:1.7.4`, `busybox:1.37.0-musl` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a cooking pot with a recipe card). It is not the Tamari logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Tamari, GPL-3.0 license, source code at https://github.com/alexbates/Tamari.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18133` | Web UI access (container port mapped to host port 18133) |
| File System: `DockerAppData/plainkit-tamari/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-tamari/`:

- `appdata -> /app/appdata (SQLite database app.db, recipe photos, database migrations and the session and token keys Tamari creates on first start)`
- `secrets -> /secrets (the first password of admin@tamari.example, generated on first start, owner-only)`
- `login -> /login (first password of admin@tamari.example, and the place for the allow-sign-up and reset-admin-password files)`

No files are written outside the application data root.

## Screenshots

![01-recipes](screenshots/01-recipes.png)
![02-recipe](screenshots/02-recipe.png)
![03-explore](screenshots/03-explore.png)
![04-shopping](screenshots/04-shopping.png)
