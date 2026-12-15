# mitmproxy for TerraMaster TOS 7

Docker app package of [mitmproxy](https://github.com/mitmproxy/mitmproxy) for the TOS 7 App Center.
Upstream project: https://github.com/mitmproxy/mitmproxy (MIT license). Images: `mitmproxy/mitmproxy:12.3.1` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (traffic in both directions under a magnifying glass). It is not the mitmproxy logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: mitmproxy, MIT license, source code at https://github.com/mitmproxy/mitmproxy.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18159` | Web UI access (container port mapped to host port 18159) |
| Network: Port `18160` | HTTP(S) proxy for the devices and apps you inspect, with a proxy login (container port 8080 mapped to host port 18160). Only devices with private network addresses are accepted. |
| File System: `DockerAppData/plainkit-mitmproxy/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-mitmproxy/`:

- `mitmproxy -> /home/mitmproxy/.mitmproxy (certificate authority: mitmproxy-ca-cert.pem/.cer/.p12 for your devices, private key mitmproxy-ca.pem, optional config.yaml with options)`
- `login -> /login (password of the web UI, user and password of the proxy)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
mitmproxy sees and records the traffic of the devices you set to use the proxy, in memory only, and connects to the servers they contact. It does not send data anywhere else. The certificate authority in the mitmproxy folder can decrypt the HTTPS traffic of devices that trust it, keep it private.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-login](screenshots/01-login.png)
![02-flows](screenshots/02-flows.png)
![03-flow-request](screenshots/03-flow-request.png)
![04-flow-response](screenshots/04-flow-response.png)
![05-capture](screenshots/05-capture.png)
