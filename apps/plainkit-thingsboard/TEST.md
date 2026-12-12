# ThingsBoard 4.3.1.9 for TOS 7: test report

Package: `plainkit-thingsboard` (x86_64 and aarch64: `thingsboard/tb-node:4.3.1.9`, `postgres:16.16-alpine3.25` and
`alpine:3.25.0` are published for both on Docker Hub). The application image is the upstream project's official
image, unmodified.

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directory is owned by 1000:1000, then the images are pulled, created and started. The app was opened from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS
(`window.isSecureContext` is false there, and every step below still works).

## Packaging notes

- Version line. ThingsBoard 4.4.0 and later are released under the Business Source License, so this package stays
  on the 4.3 line, which is Apache-2.0 (`LICENSE` at tag v4.3.1.9) and still gets maintenance releases from
  upstream (4.3.1.9 was published on 2026-11-24).
- Three containers: `-secrets` (Alpine, writes a random 32-byte database password and a random 64-byte JWT signing
  key on the first start, umask 077), `-db` (PostgreSQL 16) and the ThingsBoard node. All run as `user: 1000:1000`.
  The ThingsBoard container has a read-only root filesystem, all capabilities dropped and `no-new-privileges`, with
  `/tmp` and `/var/log/thingsboard` (GC log) as tmpfs. Port 8080 is published as 18119 (web UI and HTTP device API)
  and MQTT 1883 as 11883.
- First start. The entrypoint wrapper (bash, the image has no curl or wget) runs the upstream installer
  (`INSTALL_TB=true`, no demo data). The installer and a following short server start listen on 127.0.0.1 only.
  During that start the wrapper logs in as `sysadmin@thingsboard.org` with the upstream default password and
  changes it through the REST API (`/api/auth/changePassword`) to a random password that it wrote to
  `login/admin-password.txt` (mode 644, readable with File Manager). Then it stops that server and starts the real
  one on 0.0.0.0. So the default password is never reachable from the network. Marker files in `secrets` make both
  steps run once. The first start takes about 2 to 3 minutes, later starts about 35 seconds.
- `JWT_TOKEN_SIGNING_KEY` comes from the secrets file. The installer stores it in the database (checked: the stored
  key is the random one, not the upstream default `thingsboardDefaultSigningKey`).
- `UPDATES_ENABLED=false`: no update check to the vendor. CoAP, LwM2M and Edge transports are turned off
  (`COAP_ENABLED`, `COAP_SERVER_ENABLED`, `LWM2M_ENABLED`, `LWM2M_ENABLED_BS`, `EDGES_ENABLED`) because only HTTP
  and MQTT are published. `DEVICE_CONNECTIVITY_MQTT_PORT=11883` makes the device "Check connectivity" commands show
  the published port.
- `JAVA_OPTS=-Xms256M -Xmx1024M`. Memory after the tests: about 1.3 GB for ThingsBoard and 110 MB for PostgreSQL.
  Image size: about 1.05 GB compressed for `tb-node`.
- Healthcheck: bash `/dev/tcp` request of `/login`, healthy when the page contains the web app (`<tb-root>`).

## Results

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` | check passed (x86_64 and aarch64 packages) |
| Start-up | first start: "Starting ThingsBoard installation", then "replacing the default sysadmin password (listening on localhost only)", then "sysadmin password set". During those steps the LAN port answers nothing. `id` is `uid=1000`, `touch /usr/share/thingsboard/x` and `/etc/x` fail (read-only). Listening ports in the container: 8080 and 1883 (plus random internal JVM ports that are not published) |
| Sign-in | from the LAN IP: wrong password "Invalid username or password". `sysadmin@thingsboard.org` with the default password `sysadmin` answers 401. With the password file: 200, the Tenants page opens (screenshot 06), and the session survives a page reload. The demo account `tenant@thingsboard.org` does not exist (no demo data) |
| Tenant and tenant admin | sysadmin adds tenant "Home" and the tenant admin `owner@example.com`. The activation link (shown in the UI with Activation method > Display activation link, valid for 24 hours) uses the LAN address the admin is browsing from. Opening it shows Create password, and after setting the password the user is signed in |
| Devices and telemetry | tenant admin adds "Garden sensor" and "Water tank". HTTP API `POST /api/v1/<token>/telemetry` with three readings and a batch of 55 timestamped readings: 200. Wrong token: 401. Client attributes on "Water tank": 200 and readable. MQTT on port 11883 with `mosquitto_pub -u <token> -t v1/devices/me/telemetry`: CONNACK 0, values shown in Latest telemetry (screenshot 02). Wrong token: "Connection Refused: not authorised" |
| Check connectivity | the device dialog shows `mosquitto_pub ... -h <LAN IP> -p 11883 ...` (screenshot 03) |
| Dashboard | Dashboards > Add dashboard > Create new dashboard "Garden", Add new widget > Charts > Time series chart, datasource Garden sensor / temperature, Save: the chart shows the last hour (screenshot 01) |
| Customers and roles | customer "Neighbor" with user `neighbor@example.com`, "Garden sensor" assigned to the customer. The customer user sees only "Garden sensor" (screenshot 05) and reads its telemetry. Reading "Water tank" 403, creating a device 403, deleting "Garden sensor" 403. Tenant admin on `/api/tenants` 403. Anonymous `/api/tenant/devices` 401 |
| Uninstall + reinstall (data kept) | healthy again after about 35 seconds, installer and password step are skipped (markers). Tenant, users, both passwords, devices, 62 telemetry points, attributes, dashboard and customer assignment are unchanged |
| Clean reinstall | the final compose file was installed once more from empty folders: same first-start sequence, healthy, password file login 200 |
| Logs | no ERROR lines in normal operation. On the first start the short localhost-only server logs one failed attempt to clone the upstream gateway dashboard repository ("TransportException: No such file or directory"). The real server started right after it logs "[gateways-dashboard] Initialized repository" |
| Outbound requests | server: clones `https://github.com/thingsboard/gateway-management-extensions` for the built-in Gateways dashboard (upstream behaviour, works without it). Browser: `api.github.com` (the GitHub star counter in the header) and `iot-hub.thingsboard.io` (the IoT Hub catalog and its pictures on the tenant home page, screenshot 04) |

## Notes for users and reviewers

- The description (`important`) explains the first-start time and memory need, the sign-in as
  `sysadmin@thingsboard.org` with the password file (which keeps only the first password), how to create a tenant
  admin with Display activation link, that no e-mail is sent, the MQTT port 11883 and HTTP port 18119 for devices,
  and backing up the app folder.
- Trademark: ThingsBoard is a trademark of ThingsBoard, Inc. The package uses the name only to identify the
  software, says it is not affiliated with or endorsed by ThingsBoard, Inc. (description, `auth`, README), and uses
  its own icon instead of the ThingsBoard logo.
- Data: `DockerAppData/plainkit-thingsboard` (`db`, `secrets`, `login`).
- License: Apache-2.0 (`LICENSE` at tag v4.3.1.9).
- Icon: drawn for this package (a gauge with a wireless sensor dot), 7 elements, 0.7 KB.
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues
