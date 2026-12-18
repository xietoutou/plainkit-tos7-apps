# Fidus Writer for TerraMaster TOS 7

Docker app package of [Fidus Writer](https://github.com/fiduswriter/fiduswriter) for the TOS 7 App Center.
Upstream project: https://github.com/fiduswriter/fiduswriter (AGPL-3.0 license). Images: `fiduswriter/fiduswriter:4.1.23` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a manuscript page with a citation mark and a pen nib). It is not the Fidus Writer logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Fidus Writer, AGPL-3.0 license, source code at https://github.com/fiduswriter/fiduswriter.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18176` | Web UI access (container port mapped to host port 18176) |
| File System: `DockerAppData/plainkit-fidus-writer/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-fidus-writer/`:

- `data -> /data (fiduswriter.sqlite3 with accounts, documents, bibliographies and books, media with uploaded images, secret-key.txt and hash-seed.txt, configuration.py written on each start, your own custom-settings.py, and the built web app with its JavaScript packages)`
- `login -> /login (admin-password.txt, the sign-in of the administrator)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Fidus Writer keeps everything on the NAS: accounts, documents with their revisions and comments, bibliographies, books and settings in SQLite (data/fiduswriter.sqlite3), uploaded images in data/media, and the sign-in key in data/secret-key.txt. Uploaded images are served under /media/ with random file names that only users with access to a document get to see. Data goes out only in these cases: on the first start and the first start after an app update the NAS downloads JavaScript packages from registry.npmjs.org (no user data), a citation search in Crossref, DataCite, GESIS, Europe PMC or Zenon sends the search words to that service, and e-mails are sent only if you add SMTP settings (otherwise invitation, password reset and feedback e-mails are only noted in the log without their content). Nothing else is sent out.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-sign-in](screenshots/01-sign-in.png)
![02-documents](screenshots/02-documents.png)
![03-editor](screenshots/03-editor.png)
![04-images](screenshots/04-images.png)
