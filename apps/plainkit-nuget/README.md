# nuget-server for TerraMaster TOS 7

Docker app package of [nuget-server](https://github.com/kekyo/nuget-server) for the TOS 7 App Center.
Upstream project: https://github.com/kekyo/nuget-server (MIT license). Images: `kekyo/nuget-server:1.14.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a parcel box with a download arrow). It is not the nuget-server logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: nuget-server, MIT license, source code at https://github.com/kekyo/nuget-server.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18235` | Web UI access (container port mapped to host port 18235) |
| File System: `DockerAppData/plainkit-nuget/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-nuget/`:

- `data -> /data (config.json, users.json, totp.key)`
- `packages -> /packages (the NuGet packages as files)`
- `login -> /login (login.txt with the admin user name and password)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
nuget-server keeps the packages as files (.nupkg, .nuspec and icons) in packages/, and in data/ the settings (config.json, with the session secret), the users (users.json: scrypt password hashes, hashed API passwords, encrypted two-step sign-in secrets) and the key for these secrets (totp.key). Sessions are kept in memory only. login/ holds the first admin password. nuget-server has no telemetry or update check and connects to no other host. The packaged UI page does not load the web font from fonts.googleapis.com, the browser contacts only the app.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-packages](screenshots/01-packages.png)
![02-package-details](screenshots/02-package-details.png)
![03-upload](screenshots/03-upload.png)
![04-menu](screenshots/04-menu.png)
![05-api-passwords](screenshots/05-api-passwords.png)
![06-add-user](screenshots/06-add-user.png)
![07-phone](screenshots/07-phone.png)
