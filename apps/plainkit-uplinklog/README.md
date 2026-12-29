# UplinkLog for TerraMaster TOS 7

[UplinkLog](https://github.com/xietoutou/uplinklog) is an original app written by PlainKit for the TOS 7 App Center.
Source code: https://github.com/xietoutou/uplinklog (MIT license). Images: `plainkit/uplinklog:1.0.0` (Docker Hub, built from that source).
The icon is the UplinkLog logo, drawn for this app (signal bars with a rising line).

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: UplinkLog, MIT license, written by PlainKit, source code and Dockerfile at https://github.com/xietoutou/uplinklog.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18256` | Web UI access (container port mapped to host port 18256) |
| File System: `DockerAppData/plainkit-uplinklog/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-uplinklog/`:

- `data -> uplinklog.db: check results, outages, speed tests, notification channels, settings`
- `login -> admin-password.txt with the first admin password, and the reset-password marker`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
UplinkLog keeps everything in data/uplinklog.db (mode 600 for uid 1000): check results, outages and their notes, latency, packet loss and speed-test history (400 days by default), the public IP address and its changes, the route to the internet (router and provider hop addresses), notification channels with their secrets, settings and the scrypt hash of the admin password. The first admin password is in login/admin-password.txt. Network use: every 30 seconds it pings or opens the check targets (by default 223.5.5.5, 119.29.29.29, 1.1.1.1, 8.8.8.8, connect.rom.miui.com and cp.cloudflare.com, editable in Settings) and resolves two names through the NAS's DNS server. Once a day and after an outage it traces the route with short-lived pings. Every 10 minutes it asks one of myip.ipip.net, api.ipify.org, ipv4.icanhazip.com or ifconfig.me for the public address (0 turns this off). At the scheduled hours (04:00 and 21:00 by default) it runs a speed test against Cloudflare, the Alibaba Cloud, Tsinghua TUNA or USTC mirror or your own address, at most 300 MB each way by default. It also sends to the notification services you add. No telemetry, no update check. The browser loads nothing from outside.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-overview](screenshots/01-overview.png)
![02-outages](screenshots/02-outages.png)
![03-speed](screenshots/03-speed.png)
![04-report](screenshots/04-report.png)
![05-notifications](screenshots/05-notifications.png)
![06-settings](screenshots/06-settings.png)
![07-activity](screenshots/07-activity.png)
![08-overview-zh](screenshots/08-overview-zh.png)
![09-phone](screenshots/09-phone.png)
