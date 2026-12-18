# Glass Keep for TerraMaster TOS 7

Docker app package of [Glass Keep](https://github.com/nikunjsingh93/react-glass-keep) for the TOS 7 App Center.
Upstream project: https://github.com/nikunjsingh93/react-glass-keep (MIT license). Images: `nikunjsingh/glass-keep:1.0.22` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a frosted note card with a checklist and a pin). It is not the Glass Keep logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Glass Keep, MIT license, source code at https://github.com/nikunjsingh93/react-glass-keep.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18178` | Web UI access (container port mapped to host port 18178) |
| File System: `DockerAppData/plainkit-glass-keep/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-glass-keep/`:

- `data -> /app/data (notes.db with accounts and notes including their images, jwt-secret.txt, and ai-models with the AI model once it was downloaded)`
- `login -> /login (admin-password.txt, the sign-in of the administrator)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Glass Keep keeps everything on the NAS: accounts, notes with their images, checklists, drawings, tags and sharing in SQLite (data/notes.db), and the session signing key in data/jwt-secret.txt. Notes are shown only to their owner and to the users they are shared with. Nothing is sent out by default and the web app loads no outside fonts or scripts. Data goes out only in one case: when a user has turned on the AI assistant and asks the first question, the NAS downloads the model file (about 530 MB) from Hugging Face into data/ai-models. This download contains no notes. Questions and answers are processed on the NAS and are not stored.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-sign-in](screenshots/01-sign-in.png)
![02-notes](screenshots/02-notes.png)
![03-note](screenshots/03-note.png)
![04-admin-panel](screenshots/04-admin-panel.png)
