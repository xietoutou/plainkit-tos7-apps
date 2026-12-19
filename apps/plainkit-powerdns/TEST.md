# Poweradmin 4.5.1 with PowerDNS 5.0 for TOS 7: test report

Package: `plainkit-powerdns` (x86_64 and aarch64). Images, used unmodified and pulled from Docker Hub for amd64 and
arm64:

- `poweradmin/poweradmin:4.5.1`: Poweradmin 4.5.1 (https://github.com/poweradmin/poweradmin, GPL-3.0-or-later), the
  image the project publishes (FrankenPHP / PHP 8.4 on Alpine).
- `powerdns/pdns-auth-50:5.0.11`: PowerDNS Authoritative Server 5.0.11 (https://github.com/PowerDNS/pdns, GPL-2.0),
  the image PowerDNS publishes.
- `busybox:1.37.0-musl`: makes the session key, the first admin password and the login file on the first start.

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the images are pulled, created and started. All zones, names and
addresses in the tests and screenshots are made up (private ranges 192.168.1.0/24, 10.0.20.0/24, fd00::/8).

## Packaging notes

- Three containers, all running as `1000:1000` with a read-only root file system, all capabilities dropped and
  `no-new-privileges` (`CapEff` 0 in each).
  - `plainkit-powerdns-secrets` (busybox): on the first start it writes a random session key and a random admin
    password (`Pd-` and 20 hex characters) to `secrets/` (600), and `login/admin-password.txt` (644) with
    `Username: admin` and that password. Then it idles.
  - `plainkit-powerdns` (Poweradmin): the image's own entrypoint creates `db/pdns.db` on the first start with the
    PowerDNS 5.0 schema and the Poweradmin tables. A short wrapper sets `PA_CREATE_ADMIN` only while the database
    has no user at all, so the admin account is created once and a renamed or deleted admin never comes back.
    The settings file is generated from environment variables into `/tmp` (tmpfs) on every start, the session
    key comes from `secrets/`. Port 8080 inside, 18204 on the NAS. Mail is off.
  - `plainkit-powerdns-dns` (PowerDNS): started directly with `pdns_server` (the image's start-up script writes into
    `/etc`, which is read-only here), backend `gsqlite3` on the same `db/pdns.db`. Port 5300 inside, 18205 TCP and
    UDP on the NAS. Port 53 is not used so the app does not clash with a DNS service already running on the NAS.
- Poweradmin writes zones and records straight into the database. PowerDNS' zone cache would only notice a new
  zone after 5 minutes, so it is turned off (`zone-cache-refresh-interval=0`), and the packet, query and negative
  caches last 10 seconds. With these settings a zone or record added in the browser was answered at once, and a
  name that had just been asked for (negative answer cached) within 10 seconds.
- `security-poll-suffix` is empty: PowerDNS does not send its version check query to powerdns.com.
- The database files are created with umask 077 (600).

## x86_64 results

| Check | Result |
|---|---|
| First start | all three containers healthy after 10 s |
| Sign in with the login file | works, wrong password refused |
| Add zone `home.lan` (Native) and 5 records at once | "Zone has been added", "5 record(s) have been added" |
| DNS to port 18205 (TCP, plus UDP for an A record) | A, AAAA, CNAME, MX, TXT, SOA and PTR answered with the AA flag; unknown name in the zone: NXDOMAIN; zone not hosted (`example.com`): REFUSED |
| Reverse zone `1.168.192.in-addr.arpa` | PTR `10.1.168.192.in-addr.arpa` -> `nas.home.lan` |
| Record added while the server runs | answered within 10 s |
| Restart (`docker compose restart`) | healthy after about 8 s, zones and records answered, sign-in works, no second admin created |
| Password changed under Account > Change password, then restart | new password works, old one refused, still one user |
| Stop | 1.5 s (`plainkit-powerdns-dns` exits 143 on SIGTERM, the others 0) |
| Reinstall (down, then up with the same data) | healthy after about 8 s, zones and changed password kept |
| Memory | web 111 MB, DNS 49 MB, secrets under 1 MB |
| Secrets in logs | session key and passwords do not appear in any container log |
| Browsing 9 pages (sign-in, start, zones, records, add records, reverse zones, add zone, users, zone templates) | no request to any other host, no HTTP error |

## aarch64 results

The arm64 images (`docker image inspect` reports arm64 for all three) were installed the same way under QEMU
user-mode emulation (binfmt). `uname -m` is aarch64 in all three containers, all run as uid 1000.

| Check | Result |
|---|---|
| First start | all healthy after 25 s, admin created, PowerDNS bound to 0.0.0.0:5300 TCP and UDP |
| Sign in, add zone and 5 records | works |
| DNS over TCP | A, CNAME and MX answered, NXDOMAIN for an unknown name, REFUSED for `example.com` |
| Password changed in the web interface, stop and start | healthy after 25 s, new password works, old one refused, one user, record added before the stop still answered |
| Record added while the server runs | answered within 10 s |
| Stop | 1.8 s |
| Memory (under emulation) | web 245 MB, DNS 67 MB |

## Known limits

- The login file keeps the first password. After a change in the web interface it is out of date (said in the
  app description).
- PowerDNS runs as a standalone primary server: secondary (slave) zones and supermasters can be entered in
  Poweradmin but are not transferred. DNSSEC signing is not offered (it needs the PowerDNS API, which is not
  enabled in this package).
- Clients normally ask port 53, so the router or a local resolver has to forward the local zone to port 18205
  (explained in the app description with a test command).
