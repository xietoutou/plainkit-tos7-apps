# MQTTX Web 1.13.3 for TOS 7: test report

Package: `plainkit-mqttx` (x86_64 and aarch64), image `emqx/mqttx-web:v1.13.3`
(official, multi-arch, Docker Hub). The image's static web server is started on container port 8080
(`http-server -p 8080`) so the non-root user does not need a privileged port.

Environment: Ubuntu 22.04, Docker 24.0.7 / Compose v2, install simulated the way the App Center does it
(pull, create, start). The web UI was opened from another machine through the host's LAN IP over plain HTTP,
the way users open it on a NAS. A temporary EMQX 5.8.6 broker on the same LAN host served as the MQTT broker.

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` (both architectures) | check passed |
| Container user | uid=1000 gid=1000 (no root, no privileged mode, no host network, no volumes) |
| Start-up | healthy after about 35 s (healthcheck `GET /`) |
| Web UI | `http://<NAS-IP>:18883` opens MQTTX Web (screenshot 01) |
| Connect | new connection to `ws://<LAN broker>:8083/mqtt`, MQTT 5.0: connected (screenshot 02) |
| Subscribe and publish | subscribed to `home/#`, published JSON to `home/livingroom/temperature`; the message went through the broker and came back on the subscription (screenshot 03) |
| Uninstall / reinstall | healthy again after 35 s |

Notes for users and reviewers

- Browsers can only use MQTT over WebSocket (ws:// or wss://), not plain TCP port 1883.
- MQTTX Web stores connections and message history in the browser (IndexedDB). Nothing is written to the NAS,
  so the package mounts no volumes.
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues
