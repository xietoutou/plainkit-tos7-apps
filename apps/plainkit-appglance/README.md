# AppGlance for TerraMaster TOS 7

[AppGlance](https://github.com/xietoutou/appglance) is an original app written by PlainKit for the TOS 7 App Center.
Source code: https://github.com/xietoutou/appglance (MIT license). Images: `plainkit/appglance:1.0.0` (Docker Hub, built from that source).
The icon is the AppGlance logo, drawn for this app (an eye over three status lights).

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: AppGlance, MIT license, written by PlainKit, source code and Dockerfile at https://github.com/xietoutou/appglance.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18255` | Web UI access (container port mapped to host port 18255) |
| File System: `DockerAppData/plainkit-appglance/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-appglance/`:

- `data -> appglance.db: checks, history, outages, notification channels, settings`
- `login -> admin-password.txt with the first admin password, and the reset-password marker`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
AppGlance keeps everything in data/appglance.db (mode 600 for uid 1000): your checks, their results and response times for up to 90 days, outages, notification channels with their secrets, settings and the scrypt hash of the admin password. The first admin password is in login/admin-password.txt. AppGlance connects only to the NAS itself (to check the apps and, during a scan, the ports 8000-19999, 5443 and 8181), to the addresses you add yourself and to the notification services you set up. Nothing is sent before you add a notification channel. There is no telemetry and no update check. The browser loads nothing from outside.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-dashboard](screenshots/01-dashboard.png)
![02-detail](screenshots/02-detail.png)
![03-detail-down](screenshots/03-detail-down.png)
![04-discover](screenshots/04-discover.png)
![05-add](screenshots/05-add.png)
![06-notifications](screenshots/06-notifications.png)
![07-channel-form](screenshots/07-channel-form.png)
![08-settings](screenshots/08-settings.png)
![09-activity](screenshots/09-activity.png)
![10-dashboard-zh](screenshots/10-dashboard-zh.png)
![11-phone](screenshots/11-phone.png)
![12-public](screenshots/12-public.png)
