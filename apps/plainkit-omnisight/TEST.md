# OmniSight 2.7.10 for TOS 7: test report

Package: `plainkit-omnisight` (x86_64 and aarch64). Image, used unmodified and pulled from Docker Hub:
`caglaryalcin/omnisight:v2.7.10` (the project's own multi-arch image, OmniSight: GPL-2.0).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the image is pulled, the container is created and started. OmniSight
was used from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. The watched
systems in the tests and screenshots are test containers and addresses on the test network (two Linux agents in
Alpine containers named media-server and backup-server, service checks to the test host and to an unused address
named Printer), no real systems.

## Packaging notes

- One container, `1000:1000` (upstream's image starts as root and drops to its own user), all capabilities dropped,
  `no-new-privileges`, read-only root file system, `/tmp` as tmpfs. Everything is kept in `data/`.
- First administrator: upstream shows a setup page on the first visit that lets whoever opens it first create the
  administrator. Here the account is created before OmniSight starts, from `login/login.txt` (644). A random password
  is written there when the file is missing, and the user can put another user name or password in it before the
  first start. So the setup page is never open. After that the file is not read (passwords are changed in OmniSight).
- Self-registration: upstream lets anyone create a read-only account on the sign-in page. The first `config.yaml`
  turns it off (`security.selfRegistrationEnabled: false`, the same switch as "Allow read-only sign-up" in
  Settings > Users & roles).
- Forgotten password: upstream's terminal command (`npm run reset-password`) writes its older single-user file,
  which OmniSight ignores once `users.yaml` exists, so it does not help a locked-out administrator. Here the login
  file is used: new password and a line `Reset: yes`, then a restart. The entrypoint sets the password of that user,
  removes its two-factor secret, deletes the sessions and changes the line to `Reset: done`.
- Nothing is loaded from other hosts unless the user sets it up. Upstream's code is copied to `/tmp` at each start
  (with links to the image's `node_modules` and to `data/`) and in that copy:
  - the Google Fonts link is removed (the system font is used, Inter is only the first choice in the font list),
  - platform icons point to `/api/icons/` (OmniSight's own folder `data/icons/`) instead of cdn.jsdelivr.net. When
    the picture is not there, the page shows OmniSight's built-in icon (upstream's own fallback). Pictures uploaded
    with Browse… work as upstream,
  - the update check (GitHub releases, asked by every page) answers that there is no update.
  The entrypoint checks the changes and stops with a message if upstream's files no longer match. The public IP
  lookup (api.ipify.org) is switched off with upstream's `OMNISIGHT_PUBLIC_IP_LOOKUP=false`.
- Ping checks: upstream's `ping` (iputils with the NET_RAW file capability) cannot run with all capabilities dropped
  and `no-new-privileges`. A `ping` link to BusyBox is put first in the PATH of the app. BusyBox's ping uses the
  kernel's unprivileged ICMP sockets (Docker allows them in containers), same options and output.

## Results (x86_64)

| Test | Result |
|---|---|
| Fresh install: `login/login.txt` written with a random password, administrator created, healthy after about 6 s. Processes uid 1000, CapEff 0, NoNewPrivs 1. Writing outside `data/` fails (read-only root) | PASS |
| Sign-in with the file's password works, a wrong password is refused. Setup page and `POST /api/onboarding/complete` refused (already set up), `POST /api/register` refused (registration disabled), `/api/set-password` without a session refused, the API without a session is 401, a made-up session cookie is refused | PASS |
| Setup: service checks (HTTP, TCP, ping), two Linux agents installed with the command from Settings > Linux Servers > Add System (they report CPU, memory, disk, uptime and pending updates), dashboard, Linux servers with history charts, service checks with history, agents list, event log. The ping checks work (BusyBox ping). The check on an unused address shows down and raises an alert | PASS |
| Users: a read-only user and an operator created by the administrator. The read-only user must change the temporary password first, then sees addresses masked, cannot save settings or create users (403) | PASS |
| Password changed in Profile: the new one works. Forgotten password with the file (`Reset: yes`, restart): the file's password works, the changed one is refused, the old session is gone, the file says `Reset: done`, later restarts change nothing. `Reset: yes` with an unknown user name: the message, the app does not start until the file is fixed | PASS |
| Login file on a fresh install: password without an uppercase letter: the message, nothing created. Custom user name `boss`: that account is created (no `admin`). File changed after setup without `Reset`: ignored | PASS |
| Saving settings keeps self-registration off ("Allow read-only sign-up" shows off) | PASS |
| Browser: signed in (dashboard, Linux servers, settings, topology, agents, event log, profile, about, documentation, status page) and signed out (sign-in, setup and status pages, forgotten password), it contacts only the app's host. Update check: no update, no request to GitHub | PASS |
| Connections: during a 120 s watch, outgoing only to the configured check targets and the local health endpoint, incoming from the browsers and agents | PASS |
| No passwords or tokens in the logs (the log masks user names) | PASS |
| `docker restart`: answering after 1.4 s, data kept. `docker kill` then start: answering after 1.6 s. `docker stop` 0.5 s, exit 0. Compose down and up: healthy after 5.7 s, data kept | PASS |
| Memory: about 110 MB with two agents and five checks. Image: about 61 MB download, 226 MB unpacked | PASS |

## aarch64

The arm64 image (`docker image inspect` reports arm64) was installed the same way under QEMU user-mode emulation
(binfmt) with the same compose file: healthy after 11 s, `uname -m` aarch64, process uid 1000, CapEff 0. The login
file was written and the administrator created, sign-in with it works, registration and the setup page are refused,
the API without a session is 401, the update check answers without contacting GitHub, and the app's ping
(BusyBox) works.

## Notes for users

- Settings > Linux Servers > Add System shows the agent command for Linux servers (systemd) and a Docker variant.
  The agent connects to the NAS address shown there, so the servers must reach the NAS on port 18229.
- Passkey sign-in needs HTTPS in the browser (WebAuthn), so over plain HTTP use the password and, if wanted,
  two-factor sign-in with an authenticator app.

## Screenshots

`screenshots/`: 01 the dashboard, 02 Linux servers with the history of one server, 03 service checks with their
history, 04 the agents list, 05 the event log, 06 the service check settings, 07 users and roles.
