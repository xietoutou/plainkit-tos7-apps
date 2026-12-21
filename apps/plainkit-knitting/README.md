# Knitting Library for TerraMaster TOS 7

Docker app package of [Knitting Library](https://github.com/ZeetLex/knitting-library) for the TOS 7 App Center.
Upstream project: https://github.com/ZeetLex/knitting-library (MIT license). Images: `zeetlex/knitting-library:1.0.4` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (an open book with a ball of yarn and two needles). It is not the Knitting Library logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Knitting Library, MIT license, source code at https://github.com/ZeetLex/knitting-library.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18234` | Web UI access (container port mapped to host port 18234) |
| File System: `DockerAppData/plainkit-knitting/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-knitting/`:

- `data -> /data (SQLite database recipes.db, pattern files in recipes, yarn photos in yarns)`
- `login -> /login (login.txt with the admin user name and password)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Knitting Library keeps users (bcrypt password hashes), sessions, patterns with their pages, notes and drawings, projects, yarns, inventory and settings in a SQLite database in data/recipes.db, pattern files in data/recipes and yarn photos in data/yarns. login/ holds the first admin password. The upstream release check (api.github.com every six hours) is turned off in this package and there is no telemetry. The browser loads nothing from other hosts. Only features the user starts go out: AI text recognition to the AI service set up in the settings, reading yarn details from a shop link the user enters, and e-mail through a mail server set up in the settings.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-home](screenshots/01-home.png)
![02-recipes](screenshots/02-recipes.png)
![03-pattern](screenshots/03-pattern.png)
![04-row-counter](screenshots/04-row-counter.png)
![05-inventory](screenshots/05-inventory.png)
![06-users](screenshots/06-users.png)
![07-phone](screenshots/07-phone.png)
