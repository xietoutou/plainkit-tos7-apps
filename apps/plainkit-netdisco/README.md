# Netdisco for TerraMaster TOS 7

Docker app package of [Netdisco](https://github.com/netdisco/netdisco) for the TOS 7 App Center.
Upstream project: https://github.com/netdisco/netdisco (BSD-3-Clause license). Images: `netdisco/netdisco:2.122001-web`, `netdisco/netdisco:2.122001-backend`, `postgres:18.7-alpine3.25`, `busybox:1.37.0-musl` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a switch with linked devices). It is not the Netdisco logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Netdisco, BSD-3-Clause license, source code at https://github.com/netdisco/netdisco.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18206` | Web UI access (container port mapped to host port 18206) |
| File System: `DockerAppData/plainkit-netdisco/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-netdisco/`:

- `db -> /var/lib/postgresql (PostgreSQL database with the devices, ports, addresses, job log and users)`
- `config -> /home/netdisco/environments (deployment.yml: database connection and SNMP communities, owner-only, reloaded when saved)`
- `secrets -> /secrets (the database password and the first admin password, generated on the first start, owner-only)`
- `login -> /login (admin-password.txt with the admin user name and first password)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Netdisco keeps in its PostgreSQL database in db/: the network devices it discovers with their names, locations, contacts, ports, VLANs and neighbours, the MAC and IP addresses seen on switch ports and in ARP tables with first and last seen times, NetBIOS names of computers, the job log, and user names with salted password hashes. The SNMP community is in config/deployment.yml (owner-only). Nothing is sent to the developers and the web pages load nothing from other hosts (checked). The app itself sends SNMP queries to the devices you discover and to their LLDP or CDP neighbours, NetBIOS queries to addresses found on the network, and DNS lookups of those addresses, on the default schedule (devices once a day, MAC and ARP tables every hour).
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-sign-in](screenshots/01-sign-in.png)
![02-home](screenshots/02-home.png)
![03-device](screenshots/03-device.png)
![04-ports](screenshots/04-ports.png)
![05-inventory](screenshots/05-inventory.png)
![06-reports](screenshots/06-reports.png)
![07-job-queue](screenshots/07-job-queue.png)
![08-users](screenshots/08-users.png)
