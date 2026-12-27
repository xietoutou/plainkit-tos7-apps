# Skylite UX for TerraMaster TOS 7

Docker app package of [Skylite UX](https://github.com/Wetzel402/Skylite-UX) for the TOS 7 App Center.
Upstream project: https://github.com/Wetzel402/Skylite-UX (AGPL-3.0 license). Images: `alpine:3.25.0`, `postgres:16.16-alpine3.25`, `wetzel402/skylite-ux:2026.12.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a calendar page with two list lines and a check mark). It is not the Skylite UX logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Skylite UX, AGPL-3.0 license, source code at https://github.com/Wetzel402/Skylite-UX.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18252` | Web UI access (container port mapped to host port 18252) |
| File System: `DockerAppData/plainkit-skylite-ux/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-skylite-ux/`:

- `db -> PostgreSQL data (family members, calendar, lists, integrations)`
- `secrets -> database password`
- `config -> timezone.txt (time zone of the calendar, read at each start)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Skylite UX keeps its data in the PostgreSQL database in db/ (family members with name, optional email, color and picture address, calendar events, to-do lists, shopping lists, integration settings including the API keys and calendar addresses you enter). secrets/ holds the random database password (600), config/timezone.txt the time zone. Client preferences such as theme and font stay in the browser. There is no sign-in, no telemetry and no update check. The browser loads pictures of family members from ui-avatars.com (the name is sent) unless a picture address is set, and fonts are served by the app itself. The server connects only to the iCal feeds, Google Calendar, Mealie or Tandoor servers you add. In the test the containers made no outgoing connections.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-calendar](screenshots/01-calendar.png)
![02-todos](screenshots/02-todos.png)
![03-shopping](screenshots/03-shopping.png)
![04-settings](screenshots/04-settings.png)
![05-phone](screenshots/05-phone.png)
