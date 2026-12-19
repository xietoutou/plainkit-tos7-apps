# Netdisco 2.122001 for TOS 7: test report

Package: `plainkit-netdisco` (x86_64 and aarch64). Images, used unmodified and pulled from Docker Hub for amd64 and
arm64:

- `netdisco/netdisco:2.122001-web` and `netdisco/netdisco:2.122001-backend`: Netdisco 2.122001
  (https://github.com/netdisco/netdisco, BSD-3-Clause), the images the project publishes.
- `postgres:18.7-alpine3.25`: the database.
- `busybox:1.37.0-musl`: makes the database password, the first admin password, the settings file and the login
  file on the first start.

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the images are pulled, created and started. Discovery was tested
against a test SNMP agent (net-snmp in a separate Alpine container on the app's network, `sysName lab-switch`,
community `public`). All names and addresses in the screenshots come from that test agent on a private Docker
network.

## Packaging notes

- Four containers, all running as `1000:1000` with all capabilities dropped and `no-new-privileges` (`CapEff` 0).
  The Netdisco containers also have a read-only root file system. All of them keep running (no one-shot container),
  so the App Center sees the app as running.
  - `plainkit-netdisco-secrets` (busybox): on the first start it writes a random database password and a random
    admin password (`Nd-` and 20 hex characters) to `secrets/` (600), `config/deployment.yml` (600) with the
    database connection, `no_auth: false`, `safe_password_store: true` and one read-only SNMP v2c community
    `public`, and `login/admin-password.txt` (644) with `Username: admin` and that password. Existing files are
    never rewritten. Then it idles.
  - `plainkit-netdisco-db` (PostgreSQL 18), data in `db/`, not published on the NAS.
  - `plainkit-netdisco-backend` (SNMP discovery and the scheduled jobs). On every start, before the backend itself,
    `netdisco-db-deploy` creates or upgrades the schema, the vendor lookup tables are loaded, the `admin` user
    (administrator, port control) is created only while there is no admin at all, with a bcrypt hash (cost 12, the
    same as Netdisco uses), and the session cookie key is created once. A renamed or changed admin is never reset.
    The database password is removed from the environment before the backend starts. Its health check looks for
    the backend's master process, so it turns healthy only after these steps.
  - `plainkit-netdisco` (web, port 5000 inside, 18206 on the NAS), started after the backend is healthy.
- Netdisco writes its pid file and web sessions into its home directory. With the read-only root file system,
  `NETDISCO_HOME` points to `/tmp/nd` (tmpfs) with links to the program, MIB, settings and plugin folders of the
  image. The backend loads all MIBs (no `Cannot find module` warnings).
- The web image lacks the empty `perl5/lib/perl5/5.44.0/<arch>` folders that `local::lib` checks for, so that path
  is a small tmpfs.
- `IPV=4`: the web server listens on IPv4 only, so it also starts on a NAS with IPv6 turned off.
- Memory: by default the backend starts two job workers per CPU core (32 on the 16-thread test machine, 888 MB) and
  the web server five workers (629 MB). The package sets 4 job workers (`NETDISCO_WORKERS_TASKS=4`) and 2 web
  workers (`--workers=2`), which is plenty for a home or small office network.
- Netdisco watches `config/deployment.yml` and restarts its web and backend processes when it is saved.

## x86_64 results

| Check | Result |
|---|---|
| First start | all containers healthy 10 s after start, `/health` reports `db: ok`, 1 backend, admin stored as `{CRYPT}$2a$12$...` |
| Sign in with the login file | works, wrong password refused |
| Pages without signing in | `/`, `/inventory`, `/admin/users`, `/report/deviceinventory` and a device page show only the sign-in form, the device data and API URLs answer 401 |
| Discover the test agent from the home page | device found within 3 s: name `lab-switch`, location, contact, vendor Net-SNMP, OS version, port `eth0`, device inventory report |
| SNMP community changed in `config/deployment.yml` | web and backend reloaded by themselves, discovery with a wrong community fails, after changing it back to `public` the device is found again |
| Password changed under Administrator > Change Password, then stop and start | new password works, old one refused, still one user, no second admin created |
| Stop | 1.6 s, all containers exit with code 0 |
| Restart / reinstall (down, then up with the same data) | healthy after about 6 s, device data and changed password kept |
| Memory | web 267 MB, backend 220 MB, database 95 MB, secrets under 1 MB |
| User and capabilities | uid 1000 and `CapEff` 0 in the web, backend and database containers |
| Secrets in logs | the database and admin passwords do not appear in any container log, `PGPASSWORD` is not in the environment of the running backend |
| Browsing 8 pages (sign-in, home, device, ports, inventory, report, job queue, users) | no request to any other host, no HTTP error |

## aarch64 results

The arm64 images (`docker image inspect` reports arm64 for all four) were installed the same way under QEMU
user-mode emulation (binfmt). `uname -m` is aarch64 in all containers, all run as uid 1000.

| Check | Result |
|---|---|
| First start | all healthy after 88 s, admin created, no MIB warnings, 4 job workers |
| Sign in, wrong password, pages without signing in | works, refused, sign-in form only / 401 |
| Discover the test agent | device `lab-switch` found within 6 s |
| Password changed in the web interface, stop and start | healthy after 16 s, new password works, old one refused, one user, device kept |
| Stop | 2.2 s |
| Memory (under emulation) | web 366 MB, backend 318 MB, database 160 MB |

## Known limits

- The login file keeps the first password. After a change in the web interface it is out of date (said in the
  app description).
- Netdisco only finds devices that answer SNMP (managed switches, routers, access points). The default community
  is `public`, read-only. Other communities, SNMPv3 users and write access for port and VLAN changes are set in
  `config/deployment.yml` (said in the app description).
- The test agent is a Linux host, not a switch: it has no MAC address table, so the backend skips the Macsuck and
  Arpnip jobs for it and they stay queued. With a real switch these jobs fill in the MAC and IP addresses per port.
- Right after an anonymous request to `/api/...`, the next sign-in is sent back to the sign-in page once, and the
  second try works. This is Netdisco's own behaviour, ordinary use of the web pages does not trigger it.
- The timestamps in the web interface are in UTC.
