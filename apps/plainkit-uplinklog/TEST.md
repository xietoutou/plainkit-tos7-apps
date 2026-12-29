# UplinkLog 1.0.0 for TOS 7: test report

Package: `plainkit-uplinklog` (x86_64 and aarch64). UplinkLog is an original PlainKit app. Image:
`plainkit/uplinklog:1.0.0` on Docker Hub (amd64 and arm64), built from https://github.com/xietoutou/uplinklog
(MIT) on the official `python:3.15.3-alpine3.25` image plus `tzdata`. Python standard library only, no third-party
packages, no front-end libraries.

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the image is pulled from Docker Hub, the container is created and
started. UplinkLog was used from a browser outside the Docker host's network, through the published port over plain
HTTP. The Docker host sits behind a home router and a provider line, so the route discovery saw a real router and a
real provider hop. Only for the test, a small webhook receiver (port 18301) stood in for a notification service.

## Design notes

- One container, `user: 1000:1000`, all capabilities dropped, `no-new-privileges`, read-only root file system,
  bridge network. Writes go only to `data/` (SQLite database, files 600) and `login/` (password file 644, readable in
  File Manager). No Docker socket, no shared folders, no host network.
- Pings use unprivileged ICMP datagram sockets, which Docker allows by default (`net.ipv4.ping_group_range` in the
  container's network namespace), so no `NET_RAW` is needed. If a system does not allow them, UplinkLog falls back
  to TCP connections (a refused connection still proves the host is reachable) and the route card says so.
- Every 30 seconds one round checks the targets (4 public DNS servers by ping, 2 connectivity pages by HTTP), resolves
  2 names through the NAS's DNS server and pings the router and the provider's first hop. The route is found with
  TTL-limited pings: the last private hop is the router, the first public one (CGNAT 100.64/10 included) the provider.
  When a round fails, the next rounds come every 10 seconds, and after 2 failed rounds (adjustable) an outage starts
  at the first failed round. The cause is the one closest to home: router silent = home network, provider hop silent =
  line, both answer but nothing else = provider network, only names fail = DNS.
- First start: a random 20-character administrator password is generated, stored as a scrypt hash and written to
  `login/admin-password.txt`. An empty file named `reset-password` in `login/` makes the next start write a new
  password and sign out all sessions.
- Nothing is sent to PlainKit. Outside contacts are listed in the app's privacy note: check targets, public IP
  service, speed test server (scheduled at 04:00 and 21:00, 300 MB cap each way, both adjustable or off) and the
  notification channels the owner adds. The browser loads nothing from outside (Content-Security-Policy
  `default-src 'self'`).

## x86_64 results

| Check | Result |
|---|---|
| Pull from Docker Hub, create, start | healthy after 15 s, `uid=1000 gid=1000`, log says "ping available" |
| First round | 6 of 6 targets reachable, DNS working, route found (8 hops: router at hop 3, provider at hop 4), both answer |
| Sign-in | wrong password 401, right password 200, API without session 401, state-changing request without the app's request header 403 |
| Settings | time zone taken from the browser at the first sign-in. Invalid interval, invalid target list, Telegram channel without token: 400 |
| Webhook channel | test message delivered |
| Provider-side outage (targets pointed at unreachable test addresses) | offline after 18 s, cause "provider network", closed after the targets were restored (45 s), down and up messages sent |
| Home-side outage (container network disconnected for 45 s) | cause "home network", closed after reconnect. The down message could not be sent while offline (logged quietly), the up message was delivered by the retry |
| Outage note | saved, shown in the list and in the monthly report |
| Speed test (manual, automatic server) | Cloudflare, about 414 Mbit/s down, 545 Mbit/s up, 7.5 ms, stopped at the 300 MB cap |
| Hide addresses | public IP, provider hop and public hops shown as x.x.x.N in the interface |
| Restart | `down` / `up`: healthy after 8 s, history, outages, speed tests and channels kept. `kill` + `start`: answers at once |
| Password reset | `reset-password` file: new password written, marker removed |
| Read-only root / capabilities | writes outside the volumes fail, `CapEff 0000000000000000`, not privileged, bridge network |
| Memory / image | 30 MB in use, image 55.4 MB |
| Logs | no errors or tracebacks |
| Browser | no console errors besides the expected 401 before sign-in, no request to any outside host |

## aarch64 results (QEMU emulation)

| Check | Result |
|---|---|
| Pull (arm64 image), create, start | healthy after 12 s, `uname -m` aarch64, `uid=1000`, "ping available" |
| Rounds and route | 6 of 6 targets reachable, route found (router at hop 3, provider at hop 4) |
| Sign-in | API without session 401, wrong password 401, right password 200 |
| Webhook test / speed test | delivered / TUNA mirror chosen automatically, finished without error |

## Automated tests

`python tests/test_uplinklog.py` in the source repository: 21 unit and API tests (target parsing, ICMP checksum, DNS
query and answer, route classification with double NAT and silent hops, TCP fallback, outage start and close, blips,
resume after a restart, a real round, summary texts, uptime and the monthly report, speed measurement and its
failure, input validation, and through the real server: sign-in rules and request header, settings, report and CSV
export, outage notes, backup and restore). All pass on `python:3.15.3-alpine3.25`.

## Notes

- Channels that need an outside account (DingTalk, Feishu, WeCom, ServerChan, PushPlus, Bark, ntfy, Gotify,
  Telegram, Discord, Slack, email) use the same code as PlainKit's AppGlance and follow each service's documented
  format, but were not sent to the real services during this test. The webhook channel was tested end to end.
- A speed test moves real traffic (up to 300 MB each way by default). The schedule, length, cap and upload can be
  changed in Settings, and an empty schedule turns automatic tests off.
- The webhook receiver was only used for this test and is not part of the package.
