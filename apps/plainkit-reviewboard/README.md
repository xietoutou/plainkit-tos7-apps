# Review Board for TerraMaster TOS 7

Docker app package of [Review Board](https://github.com/reviewboard/reviewboard) for the TOS 7 App Center.
Upstream project: https://github.com/reviewboard/reviewboard (MIT license). Images: `beanbag/reviewboard:8.1`, `postgres:18.7-alpine3.25`, `nginxinc/nginx-unprivileged:1.31.7-alpine3.24` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a diff page with a speech bubble). It is not the Review Board logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Review Board, MIT license, source code at https://github.com/reviewboard/reviewboard.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18156` | Web UI access (container port mapped to host port 18156) |
| File System: `DockerAppData/plainkit-reviewboard/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-reviewboard/`:

- `site -> /site (the Review Board site folder: conf/settings_local.py with the secret key, data with repositories you add and other data, htdocs with uploaded files and the static files served by nginx, logs)`
- `db -> /var/lib/postgresql (PostgreSQL database with users, repositories, review requests, diffs and reviews)`
- `secrets -> /secrets (database password, generated on the first start)`
- `login -> /login (user name, e-mail and first password of the administrator, and the place for the reset-admin-password file)`

No files are written outside the application data root.

## Screenshots

![01-login](screenshots/01-login.png)
![02-dashboard](screenshots/02-dashboard.png)
![03-diff](screenshots/03-diff.png)
![04-review-request](screenshots/04-review-request.png)
![05-admin](screenshots/05-admin.png)
