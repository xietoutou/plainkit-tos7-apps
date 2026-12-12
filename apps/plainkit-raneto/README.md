# Raneto for TerraMaster TOS 7

Docker app package of [Raneto](https://github.com/ryanlelek/Raneto) for the TOS 7 App Center.
Upstream project: https://github.com/ryanlelek/Raneto (MIT license). Images: `raneto/raneto:0.18.1` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (an open book with the Markdown mark and a magnifying glass). It is not the Raneto logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Raneto, MIT license, source code at https://github.com/ryanlelek/Raneto.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18143` | Web UI access (container port mapped to host port 18143) |
| File System: `DockerAppData/plainkit-raneto/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-raneto/`:

- `content -> /content (pages folder with the Markdown pages, one folder per category, and the images folder)`
- `config -> /config (settings.json with the site settings, and the session secret generated on the first start, owner-only)`
- `login -> /login (user name and password of the editor account)`

No files are written outside the application data root.

## Screenshots

![01-page](screenshots/01-page.png)
![02-editor](screenshots/02-editor.png)
![03-search](screenshots/03-search.png)
