# Wishlist for TerraMaster TOS 7

Docker app package of [Wishlist](https://github.com/cmintey/wishlist) for the TOS 7 App Center.
Upstream project: https://github.com/cmintey/wishlist (MIT license). Images: `cmintey/wishlist:v0.70.0`, `alpine:3.25.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon is the upstream Wishlist logo (static/android-chrome-512x512.png) traced to SVG in its original colours and simplified to fit the store icon limits (50 KB, 50 elements), so strokes are slightly bolder and the scribbled lines are shorter.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Wishlist, MIT license, source code at https://github.com/cmintey/wishlist.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18109` | Web UI access (container port mapped to host port 18109) |
| File System: `DockerAppData/plainkit-wishlist/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-wishlist/`:

- `data -> /usr/src/app/data (SQLite database: users, lists, items, claims, settings)`
- `uploads -> /usr/src/app/uploads (item pictures)`
- `login -> /login (initial password of the admin user, generated on first start)`

No files are written outside the application data root.

## Screenshots

![01-sign-in](screenshots/01-sign-in.png)
![02-wishlist](screenshots/02-wishlist.png)
![03-invite-link](screenshots/03-invite-link.png)
![04-my-claims](screenshots/04-my-claims.png)
