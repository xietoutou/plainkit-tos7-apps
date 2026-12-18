# Tianji 2.2.5 for TOS 7: test report

Package: `plainkit-tianji` (x86_64 and aarch64: `moonrailgun/tianji:2.2.5`, the official Tianji image published by
the project on Docker Hub for amd64 and arm64, with `postgres:17.12-alpine3.25` and `alpine:3.25.0`). The images
are used unmodified (Tianji: Apache-2.0).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the images are pulled, created and started. Tianji was used from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. The test website
(Harborline Docs, docs.harborline.test) and its visits are invented and were sent through the tracking API.

## Packaging notes

- All three containers run as `1000:1000`. Tianji and the secrets service have a read-only root file system
  (`/tmp` is a tmpfs), drop all capabilities and set `no-new-privileges`. Web interface, API and the tracking
  script are served on one port (12345, published as 18170), so no fixed address is needed.
- Secrets: the `secrets` service generates the PostgreSQL password and `JWT_SECRET` (signs sign-in tokens) on
  first start, mode 600. Upstream would pick a new random JWT secret at every start without it, which signs
  everybody out on each restart.
- First account: the upstream database migration creates `admin` with the password `admin`. On first start a
  background step (double fork, plain node script in the image) waits for `/health?db`, signs in with
  admin/admin, changes the password to a random one through the same API the web interface uses and writes it to
  `login/admin-password.txt` (mode 644). It does nothing once the file exists, and nothing if admin/admin no
  longer signs in (password already changed), so it never overwrites a password chosen by the user.
- Sign-up: `ALLOW_REGISTER` is off. `config/registration.txt` is created with `off`, writing `on` and restarting
  turns sign-up on, so other people can create their accounts and the owner adds them to the workspace by User ID
  (the alternative, e-mail invitations, needs an SMTP server). New accounts get the role user.
- `ALLOW_PRIVATE_NETWORK_REQUESTS=true`: upstream blocks monitors and webhooks to private addresses (it is
  written for public servers), on a NAS the point is to watch the router, the NAS itself and other devices at
  home. Only signed-in members of a workspace can add monitors.
- `DISABLE_ANONYMOUS_TELEMETRY=true`. No AI key, ClickHouse, Redis or SMTP is set, Tianji then uses PostgreSQL and
  in-memory caches only.
- The image's own start script is kept (`exec sh ./scripts/start-tianji-container.sh`): it runs the database
  migrations, the server and the bundled `tianji-reporter`, which reports the load, memory, disk and network seen
  from the container to the default workspace through localhost (it shows up as tianji-container).
- Health check: `GET /health?db` with busybox wget. Start period 120 s.

## Results (x86_64)

- Fresh install: all three containers healthy in 15 s, migrations applied, `login/admin-password.txt` written a
  few seconds later. Processes in the container: uid 1000 (node).
- Sign-in: admin with the file password 200, admin/admin 401, wrong password 401. Without a token the API answers
  401 (`user.info`, workspace endpoints), `user.register` answers 403 Not allow register.
- Website analytics: added Harborline Docs and sent 146 page views from 60 visits with different browsers,
  systems, screen sizes, languages and referrers to `/api/website/send`: overview shows 146 views, 44 visitors,
  bounce rate, traffic chart and top referrers.
- Monitors (interval 20 s): HTTP to the NAS address (about 2 ms, up), ping (works as uid 1000 without
  capabilities through Docker's unprivileged ICMP, under 0.1 ms), TCP port of the database (up) and DNS lookup
  through a chosen resolver (up). Without `ALLOW_PRIVATE_NETWORK_REQUESTS` the HTTP monitor to a LAN address
  failed with SsrfBlockedError, which is why the package sets it.
- Servers page: tianji-container online with load, network, traffic, CPU, memory and disk.
- Registration switch: `off` refuses sign-up, `on` plus restart lets a new user register (role user), back to
  `off` refuses again. The password file is untouched.
- Password change in the web API, then restart, kill (`docker kill` + start) and reinstall (`down` + `up`,
  data kept): new password works every time, old one 401, the password file is unchanged, the website, monitors
  and data are kept.
- Memory after the tests: Tianji about 230 MB, PostgreSQL about 47 MB, secrets service under 1 MB.
- No browser requests left the NAS while using the sign-in, website, monitor, server, settings and workspace
  pages.

## aarch64

The arm64 images were installed with the same package under QEMU user emulation on the same host (see the result
below), because no arm64 NAS was available.

- All images resolved to arm64 (`uname -m` aarch64 in the container). All three containers healthy after 50 s
  under emulation, `login/admin-password.txt` written.
- Sign-in with the file password 200, admin/admin 401, sign-up 403, anonymous API 401.
- 146 test page views accepted and counted (146 views, 44 visitors), HTTP, TCP and ping monitors up, ping
  from the container as uid 1000 works.

## Outside services

- Monitors and notification channels contact only the addresses and services the user adds.
- The API documentation page `/open/_ui` loads the Stoplight Elements viewer from unpkg.com and the Tianji logo
  from tianji.dev when it is opened (written into the upstream page, not used anywhere else).
- Anonymous usage telemetry is off. No AI features without an AI key.

## Notes for users

- Sign in as admin with the password from `login/admin-password.txt`. Change it under Settings > Profile, the
  file keeps the first password.
- To track a website, add it on the Website page and put the shown script tag into the pages. Visitors' browsers
  load the script from Tianji, so for a public website Tianji has to be reachable from the internet at an https
  address (reverse proxy), for pages in the home network the NAS address is enough.
- Other servers can be added on the Servers page with the reporter command shown there.
