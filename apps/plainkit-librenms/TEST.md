# LibreNMS 26.11.0 for TOS 7: test report

Package: `plainkit-librenms` (x86_64 and aarch64: `librenms/librenms:26.11.0`, the official image of the LibreNMS
project on Docker Hub for amd64, arm64 and more, plus `mariadb:11.8.10-noble`). Both images are used unmodified
(LibreNMS: GPL-3.0, its Docker files: MIT, MariaDB: GPL-2.0).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directories are owned by 1000:1000, then the images are pulled, created and started. LibreNMS was
opened from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- Three services, all `user: 1000:1000`, all capabilities dropped, `no-new-privileges`:
  - `plainkit-librenms-secrets` (the MariaDB image, read-only) creates the
    two database passwords in `secrets/` (mode 600) and `login/admin-password.txt` (mode 644, readable with File
    Manager: user `admin`, e-mail `admin@example.com`, random password) on the first start, then idles.
    `/var/lib/mysql` is a tmpfs there, so the image's `VOLUME` leaves no anonymous volume.
  - `plainkit-librenms-db` (MariaDB 11.8) with its data in `db/`.
  - `plainkit-librenms` on port 8000, published as 18157. The image's user `librenms` is uid 1000 and owns
    `/opt/librenms`. Ping: the image's `/usr/sbin/fping` carries the file capability `cap_net_raw=ep`, so it
    cannot be executed without capabilities (EPERM). The start script copies it to `/home/librenms/fping` (a
    plain copy has no file capability, plus an `fping6` wrapper calling `fping -6`) and sets LibreNMS's `fping`
    and `fping6` paths in `config.d/fping.php`. The copy pings through the unprivileged ICMP sockets Docker
    allows in every container (`net.ipv4.ping_group_range = 0 2147483647`). Checked: `CapEff`, `CapBnd` all 0,
    `NoNewPrivs: 1`, IPv4 LAN, internet and IPv6 ping work.
- The image's start (`/init`, s6-overlay as root: it rewrites files in `/etc`, chowns, and runs the services with
  `s6-setuidgid`) is not used. The package's start script does the same steps as uid 1000:
  - PHP, PHP-FPM and nginx settings are written to `/tmp` from the image's own templates in `/tpls` (same values
    as the image's defaults; `PHP_INI_SCAN_DIR` adds `/tmp/php.d`; nginx with 2 workers),
  - `.env` with the database settings (password read from `/secrets/db_password`, file mode 600, in the
    container, not in the data folder) plus `APP_KEY` and `NODE_ID`, which are generated once into `data/.env`,
    the same seeder YAML files and `config.d/autoupdate.php` (updates off) that the image writes,
  - `lnms migrate`, `artisan db:seed`, cache and config cache, as the image does,
  - the administrator is created with `lnms user:add --role=admin` from the login file when the `users` table is
    empty. The image would instead enable LibreNMS's first-run wizard (`INSTALL=user,finish`), in which the first
    visitor creates the administrator,
  - runs nginx, PHP-FPM, the LibreNMS dispatcher service (`librenms-service.py`: polling, discovery, alerts,
    billing) and the scheduler (`artisan schedule:run` at every full minute, `daily.sh` once a day, as the
    image's cron does). If one of them exits, the container exits and Docker restarts it.
- Sessions are stored in the database (`SESSION_DRIVER=database`), so users stay logged in across restarts and
  reinstalls.
- Reset: a file named `reset-admin-password` in `login/` makes the start script set the password from the login
  file on the user from the file (created when missing), set it enabled, give it the admin role, clear its
  remember token and delete its sessions and API tokens (`personal_access_tokens`); the marker is removed.
- Logs in `data/logs` are moved to `.log.1` once a day when larger than about 20 MB (the image relies on
  logrotate, which does not run here).

## Results

| Test | Result |
|---|---|
| Fresh install, both arches' compose valid (`build.py`, `check.sh`) | PASS |
| Healthy after first start (schema migration, seeding, administrator created) | PASS, 15 s |
| All processes run as uid 1000 (`ps` in the app container) | PASS |
| Log in from the LAN IP with the user name and password from the login file | PASS |
| `admin` / `admin` and a wrong password refused | PASS |
| Pages and assets use the address in the browser (LAN IP), no fixed base URL | PASS |
| Ping without any capability (copy of `fping`), LAN, internet and IPv6; ping-only device up after polling | PASS |
| SNMP v2c device (a test `snmpd`) added with `lnms device:add`: discovered with OS, memory, storage, ports, processes | PASS |
| Ping-only device added | PASS |
| Dispatcher registered (`poller_cluster`), polls both devices every 5 minutes, RRD files written to `data/rrd` | PASS |
| Graphs of traffic, memory, processor and ping latency shown in the web UI | PASS |
| Event log times shown in the browser's time zone | PASS |
| Devices, Add Device and Settings, Alerting, Email Options exist as the description says | PASS |
| API token created, `GET /api/v0/devices` from the LAN IP returns the devices, wrong token 401 | PASS |
| `validate.php`: database, schema, collation, locks, polling frequencies OK | PASS (see notes) |
| Uninstall keeping data, reinstall: healthy, browser session still valid, devices kept, administrator not created again | PASS, 10 s |
| Reset: admin with a changed password, a live browser session and an API token, then disabled and without role; marker, restart: changed password refused, file password works, settings open (admin), old session and token rejected, other user untouched, devices kept, marker removed | PASS |
| Reset with a user name that does not exist yet in the login file: created as administrator | PASS |
| Login file with a password shorter than 8 characters: the app stops with a clear message, works again after the file is fixed | PASS |
| No anonymous volumes | PASS (0) |
| Memory with two devices | LibreNMS about 120 MB, MariaDB about 155 MB, secrets <1 MB |

## Notes for reviewers

- `validate.php` reports `Python3 module issue found: ''` because `scripts/check_requirements.py` imports
  `pkg_resources`, which the image's Python 3.14 does not have. It is the same in the unmodified image; the
  dispatcher itself runs fine. It also suggests copying cron and logrotate files, which do not apply here (the
  scheduler and log size are handled by the start script), and a "no python wrapper pollers" message before the
  dispatcher's first report.
- Receiving SNMP traps and syslog messages (separate sidecar containers in LibreNMS's Docker setup, with ports 162
  and 514) is not included, the description says so.
- The first `lnms` call before the first migration logs one `Table 'librenms.config' doesn't exist` error in
  `data/logs/librenms.log`; the image's own start does the same.
