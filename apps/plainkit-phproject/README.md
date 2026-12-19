# Phproject for TerraMaster TOS 7

Docker app package of [Phproject](https://github.com/Alanaktion/phproject) for the TOS 7 App Center.
Upstream project: https://github.com/Alanaktion/phproject (GPL-3.0 license). Images: `alanaktion/phproject:apache-1.8.10`, `mariadb:11.8.10-noble`, `busybox:1.37.0-musl` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a task board with a check mark). It is not the Phproject logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Phproject, GPL-3.0 license, source code at https://github.com/Alanaktion/phproject.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18202` | Web UI access (container port mapped to host port 18202) |
| File System: `DockerAppData/plainkit-phproject/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-phproject/`:

- `db -> /var/lib/mysql (MariaDB database with users, projects, tasks, comments and settings)`
- `app -> /var/www/html (the program, copied from the image, with config.php, attachments and user pictures in uploads/, the cache in tmp/ and the log folder)`
- `secrets -> /secrets (database passwords, generated on the first start, owner-only)`
- `login -> /login (admin-password.txt with the admin user name and password)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Phproject keeps its MariaDB database on the NAS: user names, names, e-mail addresses and password hashes of the accounts, projects, tasks, comments, watchers, time records and the history of changes. Attachments and uploaded user pictures are kept in app/uploads. Nothing is sent to the developers. Outside requests: the browser loads user pictures from gravatar.com (with an MD5 hash of the user's e-mail address) for users without an uploaded picture, and the Administration page asks api.github.com for the latest release (no data sent). The Google Fonts links of the themes are removed by the package. E-mail is not sent (no mail program in the image).
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-sign-in](screenshots/01-sign-in.png)
![02-dashboard](screenshots/02-dashboard.png)
![03-issues](screenshots/03-issues.png)
![04-project](screenshots/04-project.png)
![05-task](screenshots/05-task.png)
![06-new-task](screenshots/06-new-task.png)
![07-admin](screenshots/07-admin.png)
![08-users](screenshots/08-users.png)
