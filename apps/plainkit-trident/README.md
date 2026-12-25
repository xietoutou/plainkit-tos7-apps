# Trident Studio for TerraMaster TOS 7

Docker app package of [Trident Studio](https://github.com/mugenoesis/Trident) for the TOS 7 App Center.
Upstream project: https://github.com/mugenoesis/Trident (AGPL-3.0 license). Images: `mugenoesis/trident:0.9.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a print nozzle over printed layers). It is not the Trident logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Trident Studio, AGPL-3.0 license, source code at https://github.com/mugenoesis/Trident.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18249` | Web UI access (container port mapped to host port 18249) |
| File System: `DockerAppData/plainkit-trident/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-trident/`:

- `models -> /data/models (uploaded models)`
- `output -> /data/output (sliced files, jobstore.sqlite3, printers.sqlite3, users.sqlite3)`
- `orcaslicer -> /data/orcaslicer-datadir (your OrcaSlicer profiles)`
- `config -> /config (login.txt with the account)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Trident keeps in models/ the models you upload, in output/ the sliced files of each job, jobstore.sqlite3 (jobs), printers.sqlite3 (saved printers with their addresses and, as entered, the API keys, user names, passwords or access codes for them, materials and setting profiles) and users.sqlite3 (accounts with PBKDF2 password hashes, hashed API keys, the session signing key and the auth mode), and in orcaslicer/ your own OrcaSlicer profiles. config/login.txt holds the account password in plain text (600). There is no telemetry. The server connects only to the printers you add (Moonraker, OctoPrint or Bambu in LAN mode on your network), when you test, send to or watch them. The Bambu cloud sign-in is turned off in this package. The API page /docs loads its viewer from cdn.jsdelivr.net in the browser. In the test the container made no outgoing connections.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-model](screenshots/01-model.png)
![02-sliced](screenshots/02-sliced.png)
![03-resin](screenshots/03-resin.png)
![04-printers](screenshots/04-printers.png)
![05-accounts](screenshots/05-accounts.png)
![06-phone](screenshots/06-phone.png)
