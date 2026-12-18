# Domain Admin for TerraMaster TOS 7

Docker app package of [Domain Admin](https://github.com/dromara/domain-admin) for the TOS 7 App Center.
Upstream project: https://github.com/dromara/domain-admin (MIT license). Images: `mouday/domain-admin:v1.6.80` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a globe with a padlock). It is not the Domain Admin logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Domain Admin, MIT license, source code at https://github.com/dromara/domain-admin.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18192` | Web UI access (container port mapped to host port 18192) |
| File System: `DockerAppData/plainkit-domain-monitor/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-domain-monitor/`:

- `database -> /app/database (the SQLite database database.db, the ACME account and cache, and .plainkit with the secret key for sign-in tokens and the checksum of the applied credentials)`
- `logs -> /app/logs (Domain Admin logs)`
- `login -> /login (admin-password.txt, user and password of the first administrator)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Domain Admin keeps users, groups, the domains, certificates and web monitors you add with their results, notification settings, SSH host credentials, issued certificates with their private keys, the ACME account and the logs of tasks and operations in an SQLite database in database, and its logs in logs. login holds the user and password of the first administrator. On its daily schedule and when you check by hand, the server connects to the hosts you monitor (port 443 or the port you set) to read their certificates, asks the WHOIS servers of the domain registries (port 43) for expiry dates and calls the URLs of your web monitors. The admin pages load two badges from img.shields.io. Only when you use them: importing domains or completing ICP data asks api.uomg.com for ICP records, the subdomain search asks crt.sh and api.certspotter.com, the WeChat check asks cgi.urlsec.qq.com, the IP details of an address come from ip.taobao.com, certificate requests go to Let's Encrypt or ZeroSSL, DNS checks and deployments go to the Alibaba Cloud or Tencent Cloud APIs with the keys you enter, deployments and challenge files go to your servers over SSH or to the webhook you set, and alerts go to the mail server, webhook or chat service you set (WeCom, DingTalk, Feishu, Telegram).
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-sign-in](screenshots/01-sign-in.png)
![02-dashboard](screenshots/02-dashboard.png)
![03-cert-monitor](screenshots/03-cert-monitor.png)
![04-domain-monitor](screenshots/04-domain-monitor.png)
![05-web-monitor](screenshots/05-web-monitor.png)
