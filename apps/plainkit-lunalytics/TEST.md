# Lunalytics 0.10.24 for TOS 7: test report

Package: `plainkit-lunalytics` (x86_64 and aarch64), image `ksjaay/lunalytics:0.10.24`
(official, multi-arch, Docker Hub).

Environment: Ubuntu 22.04, Docker 24.0.7 / Compose v2, install simulated the way the App Center does it
(data directories owned by 1000:1000, then pull, create, start). The web UI was opened from another
machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` (both architectures) | check passed |
| Container user | uid=1000 gid=1000 (no root, no privileged mode, no host network) |
| Start-up | healthy after about 35 s (healthcheck `GET /`) |
| First run | setup wizard: owner email, username, password, "Basic Setup" (SQLite); ends logged in |
| Login | email + password login works (screenshot 01) |
| HTTP monitor | `https://github.com`: UP, response time and certificate expiry shown (screenshot 02) |
| Ping monitor | `1.1.1.1`: UP, about 10 ms; ICMP works as the non-root user (screenshot 03) |
| TCP monitor | `8.8.8.8:53`: UP |
| Add monitor dialog | screenshot 04 |
| Uninstall / reinstall (data kept) | healthy again after 35 s; account, monitors and history still there |

Notes for users and reviewers

- The first person to open the app runs the setup wizard and becomes the owner, so finish setup right after
  installing.
- Docker container monitors need the Docker socket, which this package does not mount on purpose.
- Data: `DockerAppData/plainkit-lunalytics/data` (config.json and SQLite database) and `.../logs`.
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues
