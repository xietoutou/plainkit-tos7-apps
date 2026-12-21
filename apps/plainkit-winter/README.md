# Winter CMS for TerraMaster TOS 7

Docker app package of [Winter CMS](https://github.com/wintercms/winter) for the TOS 7 App Center.
Upstream project: https://github.com/wintercms/winter (MIT license). Images: `wintercms/winter:1.2.15` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a page with template brackets). It is not the Winter CMS logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Winter CMS, MIT license, source code at https://github.com/wintercms/winter.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18224` | Web UI access (container port mapped to host port 18224) |
| File System: `DockerAppData/plainkit-winter/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-winter/`:

- `winter -> /winter (Winter CMS: code, themes, plugins, storage with the SQLite database, uploads and media)`
- `secrets -> /secrets (application key and markers, owner-only)`
- `login -> /login (admin-password.txt with the backend name and password)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Winter CMS keeps everything in winter/: the code, themes/, plugins/ and storage/ with the SQLite database (backend accounts with password hashes and e-mail addresses, settings including any mail server password, event, request and access logs with IP addresses), uploads and media, sessions, caches and logs. secrets/ holds the application key (it encrypts cookies and sessions) and markers of the copy, the install and the last applied login file, owner-only. login/ holds the backend name and password. Updates & Plugins connects to wintercms.com only when an administrator checks for updates or installs plugins or themes there. Nothing else connects out, and the pages load nothing from other hosts (checked, with backend avatars changed from Gravatar to a built-in placeholder).
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-website](screenshots/01-website.png)
![02-dashboard](screenshots/02-dashboard.png)
![03-theme-editor](screenshots/03-theme-editor.png)
![04-media](screenshots/04-media.png)
![05-administrators](screenshots/05-administrators.png)
![06-ajax-demo](screenshots/06-ajax-demo.png)
![07-signin](screenshots/07-signin.png)
