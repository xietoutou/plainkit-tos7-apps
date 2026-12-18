# PeerBanHelper for TerraMaster TOS 7

Docker app package of [PeerBanHelper](https://github.com/PBH-BTN/PeerBanHelper) for the TOS 7 App Center.
Upstream project: https://github.com/PBH-BTN/PeerBanHelper (GPL-3.0 license). Images: `ghostchu/peerbanhelper:v9.7.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a shield with a blocked peer). It is not the PeerBanHelper logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: PeerBanHelper, GPL-3.0 license, source code at https://github.com/PBH-BTN/PeerBanHelper.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18190` | Web UI access (container port mapped to host port 18190) |
| File System: `DockerAppData/plainkit-peerbanhelper/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-peerbanhelper/`:

- `data -> /app/data (config.yml and profile.yml in config, the SQLite database in persist, IP location databases in ipdb, rule subscriptions in sub, logs, the key pair of the locally generated free license)`
- `login -> /login (webui-token.txt, the token of the web interface)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
PeerBanHelper keeps its settings, the addresses and credentials of the downloaders you add, the ban list, ban logs and peer and torrent statistics in data (YAML files and an SQLite database). It connects to the downloaders you add and reads the peers of their torrents. At start and then regularly it downloads the GeoLite2 and GeoCN IP location databases from the project (GitHub releases of PBH-BTN/GeoLite.mmdb or the mirrors pbh-static.ghostchu.com and pbh-static.paulzzh.com) and updates the rule subscriptions, by default the block list at bcr.pbh-btn.com (Rule, Rule Subscription). It checks internet access by connecting to www.google.com and www.qq.com and tests the NAT type with the public STUN servers listed in config.yml. Anonymous usage statistics (uma.pbh-btn.com) are off in this package and can be turned on under Settings. The BTN cloud network is off. If you turn it on, PeerBanHelper exchanges data with the BTN server you set, including your hashed torrent list, the peers of your torrents and your ban list when data submission is on. Alerts go to the push services you configure (Telegram, Bark, ntfy, PushDeer, PushPlus, ServerChan). The web interface loads icons from at.alicdn.com and asks api.github.com for the latest release.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-sign-in](screenshots/01-sign-in.png)
![02-status](screenshots/02-status.png)
![03-rule-subscriptions](screenshots/03-rule-subscriptions.png)
![04-ban-rules](screenshots/04-ban-rules.png)
