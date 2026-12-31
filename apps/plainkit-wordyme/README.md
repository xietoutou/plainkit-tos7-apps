# WordyMe for TerraMaster TOS 7

Docker app package of [WordyMe](https://github.com/TeamCoderz/WordyMe) for the TOS 7 App Center.
Upstream project: https://github.com/TeamCoderz/WordyMe (AGPL-3.0 license). Images: `teamcoderz/wordyme:1.4.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (an open book with a bookmark). It is not the WordyMe logo. WordyMe is a trademark of TeamCoderz Ltd.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: WordyMe, AGPL-3.0 license, source code at https://github.com/TeamCoderz/WordyMe.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18259` | Web UI access (container port mapped to host port 18259) |
| File System: `DockerAppData/plainkit-wordyme/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-wordyme/`:

- `storage -> local.db (account, notes, search index), revisions/ (saved versions), attachments/, images/ and covers/`
- `login -> login.txt with the email and password of the sign-in`
- `config -> auth-secret, the generated key that signs the sessions`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
WordyMe keeps everything on the NAS (files 600, folders 700, uid 1000): storage/ holds the SQLite database (the account with a hashed password, sessions with IP address and browser name, notes, search index), the saved versions, attachments and pictures. login/login.txt holds the sign-in and config/auth-secret the key that signs the sessions. The server makes no outside connections: no telemetry, and the upstream update check (api.github.com) is turned off. The browser loads the app only from the NAS. Outside services are used only by your action: the diagram editor opens embed.diagrams.net (diagrams.net, the diagram you draw is edited in that page), an embedded YouTube video loads www.youtube-nocookie.com (Google), an embedded web page loads its own address, and the API reference page /api/docs loads a script from cdn.jsdelivr.net (jsDelivr). Each of them sees your IP address.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-home](screenshots/01-home.png)
![02-document](screenshots/02-document.png)
![03-editor](screenshots/03-editor.png)
![04-formula](screenshots/04-formula.png)
![05-search](screenshots/05-search.png)
![06-history](screenshots/06-history.png)
![07-backup](screenshots/07-backup.png)
![08-dark](screenshots/08-dark.png)
![09-phone](screenshots/09-phone.png)
![10-sign-in](screenshots/10-sign-in.png)
