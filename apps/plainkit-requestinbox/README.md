# Request Inbox for TerraMaster TOS 7

Docker app package of [Request Inbox](https://github.com/jesusnoseq/request-inbox) for the TOS 7 App Center.
Upstream project: https://github.com/jesusnoseq/request-inbox (Apache-2.0 license). Images: `jesusnoseq/request-inbox:1.2.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (an inbox tray catching an incoming arrow). It is not the Request Inbox logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Request Inbox, Apache-2.0 license, source code at https://github.com/jesusnoseq/request-inbox.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18239` | Web UI access (container port mapped to host port 18239) |
| File System: `DockerAppData/plainkit-requestinbox/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-requestinbox/`:

- `data -> /app/data (Badger database: inboxes, their settings and the captured requests)`
- `secrets -> /secrets (session signing key and token salt, made on the first start)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Request Inbox keeps in data/ (a Badger database) the inboxes with their names, responses and callbacks, and every request sent to them with its headers, body, path and the sender's address, until you clear the requests or delete the inbox. secrets/ holds the random key that signs sessions and a token salt, made on the first start. There is no sign-in, so everyone who can open the page can read the inboxes and the requests in them. In this package the server's usage statistics (PostHog) stay off, the web page's fonts (fonts.googleapis.com) and site analytics (analytics.ahrefs.com) are taken out, and the API page lists only this server. The app then contacts no other host by itself. Callbacks send requests to the addresses a user sets for them. The page's cookie notice and its links to terms and policies are upstream's: without sign-in this package sets no login cookie.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-home](screenshots/01-home.png)
![02-list](screenshots/02-list.png)
![03-inbox](screenshots/03-inbox.png)
![04-request](screenshots/04-request.png)
![05-response](screenshots/05-response.png)
![06-callback](screenshots/06-callback.png)
![07-phone](screenshots/07-phone.png)
