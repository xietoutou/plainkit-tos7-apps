# mosparo for TerraMaster TOS 7

Docker app package of [mosparo](https://github.com/mosparo/mosparo) for the TOS 7 App Center.
Upstream project: https://github.com/mosparo/mosparo (MIT license). Images: `mosparo/mosparo:v1.5.16-alpine` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a form with a shield and a check mark). It is not the mosparo logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: mosparo, MIT license, source code at https://github.com/mosparo/mosparo.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18141` | Web UI access (container port mapped to host port 18141) |
| File System: `DockerAppData/plainkit-mosparo/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-mosparo/`:

- `config -> /config (env.mosparo.php: settings, encryption key and secret, owner-only)`
- `var -> /mosparo/var (SQLite database with projects, rules and submissions, rule packages, cache and logs)`
- `resources -> /mosparo/public/resources (style sheets generated for the projects)`
- `login -> /login (first password of the administrator, and the place for the reset-admin-password file)`

No files are written outside the application data root.

## Screenshots

![01-dashboard](screenshots/01-dashboard.png)
![02-form](screenshots/02-form.png)
![03-submission](screenshots/03-submission.png)
