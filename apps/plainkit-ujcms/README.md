# UJCMS for TerraMaster TOS 7

Docker app package of [UJCMS](https://github.com/dromara/ujcms) for the TOS 7 App Center.
Upstream project: https://github.com/dromara/ujcms (GPL-3.0 license). Images: `dromara/ujcms:13.3.1`, `mariadb:11.8.10-noble`, `busybox:1.37.0-musl` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a web page with a pen). It is not the UJCMS logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: UJCMS, GPL-3.0 license, source code at https://github.com/dromara/ujcms.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18207` | Web UI access (container port mapped to host port 18207) |
| File System: `DockerAppData/plainkit-ujcms/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-ujcms/`:

- `db -> /var/lib/mysql (MariaDB database with the content, settings, statistics and users)`
- `static -> /ujcms/static (uploaded files, themes and templates, the console files and the search index)`
- `keys -> /run/secrets (one file per setting: database password, data encryption key, password pepper, token keys and the first admin password, generated on the first start, owner-only, never change them)`
- `secrets -> /secrets (database passwords, generated on the first start, owner-only)`
- `login -> /login (admin-password.txt with the admin user name and first password)`
- `cds -> /ujcms/cds (Java class data archive for faster starts, rebuilt when missing)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
UJCMS keeps in its MariaDB database in db/: the site settings, channels, articles and other content, comments, messages, form entries and votes sent by visitors with their IP addresses, visit statistics (pages, referrers, IP regions, browsers), and user accounts with salted password hashes, mobile numbers and email addresses encrypted with the key in keys/. Uploaded files, themes and the search index are in static/. Nothing is sent to the developers and the console and the sample site load nothing from other hosts (checked, the filing icon of the theme footer that loads from beian.gov.cn is turned off). The Marketplace tab under Design, Themes contacts market.ujcms.com only when you open it. Mail, SMS, cloud storage and sign-in with other services are off until you set them up.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-sign-in](screenshots/01-sign-in.png)
![02-dashboard](screenshots/02-dashboard.png)
![03-articles](screenshots/03-articles.png)
![04-editor](screenshots/04-editor.png)
![05-themes](screenshots/05-themes.png)
![06-channels](screenshots/06-channels.png)
![07-site-settings](screenshots/07-site-settings.png)
![08-site](screenshots/08-site.png)
