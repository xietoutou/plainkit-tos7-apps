# RyanSend for TerraMaster TOS 7

Docker app package of [RyanSend](https://github.com/rlittlefield/ryansend) for the TOS 7 App Center.
Upstream project: https://github.com/rlittlefield/ryansend (MIT license). Images: `ryanlittlefield/ryansend:1.12.8` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a paper plane leaving a folder). It is not a RyanSend logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: RyanSend, MIT license, source code at https://github.com/rlittlefield/ryansend.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18242` | Web UI access (container port mapped to host port 18242) |
| File System: `DockerAppData/plainkit-ryansend/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-ryansend/`:

- `data -> /data (config.yaml with the settings, link signing key and password hash)`
- `files -> /files (the files to share, read only)`
- `config -> /config (login.txt with the admin password)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
RyanSend keeps its settings in data/config.yaml: the link address, the key that signs the download links, the admin password as an Argon2 hash and the hashes of tunnel secrets made in Settings. Links are not stored, they are checked by their signature. Used single-use links are kept in memory only. config/login.txt holds the admin password in plain text. The app only reads files/. In this package the ko-fi donation image (storage.ko-fi.com) is turned off, the app then contacts no other host by itself. Let's Encrypt certificates, which contact Let's Encrypt, are off unless turned on in Settings. The container log lists requests and each download with the file path, the note and a short token id, not the token.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-signin](screenshots/01-signin.png)
![02-files](screenshots/02-files.png)
![03-folder](screenshots/03-folder.png)
![04-share](screenshots/04-share.png)
![05-settings](screenshots/05-settings.png)
![06-phone](screenshots/06-phone.png)
