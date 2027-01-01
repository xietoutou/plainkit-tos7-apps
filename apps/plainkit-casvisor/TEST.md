# Casvisor 2.1.0 for TOS 7: test report

Package: `plainkit-casvisor` (x86_64 and aarch64). Image, used unmodified and pulled from Docker Hub:
`casbin/casvisor:2.1.0` (the project's own image for amd64 and arm64, Apache-2.0).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2, first-level data directories owned by 1000:1000 as the App
Center creates them. aarch64 ran under QEMU. The app was used from a browser (headless Chromium) through the
published port over plain HTTP with a host name that is not localhost. The machines to connect to were an OpenSSH
server, a PostgreSQL 18 server, a VNC desktop and an xrdp desktop in containers of their own.

## Packaging notes

- One container, `user: 1000:1000`, read-only root file system (`/tmp` on tmpfs), all capabilities dropped,
  `no-new-privileges`. Web console 19000 inside, 18260 on the NAS. SSH gateway 18261 inside and outside, because the
  web pages show this port in the commands to copy.
- Upstream prints a random first password in the container log. Here the start script writes a random 20-character
  password to `login/login.txt` before the server runs and passes it as `adminPassword` (upstream's own setting). It
  only counts while there is no user. Later changes are made in My Account, `login.txt` is not read back.
- Casvisor writes next to its program files (browser sessions, RDP shared folders, clipboard and job files). The
  server therefore runs in `/work`, with links to the read-only program files. Large uploads are buffered there too
  (`TMPDIR`), not in memory.
- `umask 077`: all files are 600, folders 700. Saved passwords are encrypted with `db/credential.key`.
- The MySQL and PostgreSQL proxy ports for desktop clients (off by default upstream) are not published. Databases are
  opened in the web console.

## Results

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` (both architectures) | check passed |
| First start | healthy after 6 seconds (x86_64), 7 seconds (aarch64, QEMU). uid 1000, `CapEff` 0, writing to `/` fails (read-only) |
| Sign-in | right password accepted, wrong password refused. Without signing in, machines and users answer 403 and `/metrics` 404. A request from another origin is refused with 403 |
| Permissions | a normal user sees no machine and cannot connect until a permission exists, then only the permitted one. User list and adding machines: 403 |
| SSH in the browser | terminal works, a command rule blocked `rm -rf /config/backup` and the folder stayed. 200 MB upload in the file panel |
| RDP, VNC, PostgreSQL in the browser | desktop shown, keyboard input works. SQL query with result table |
| SSH gateway (18261) | `ssh` with a registered key, blocked command refused, 60 MB `scp` up and down identical. Unknown key and password sign-in refused, port forwarding without the right refused |
| Recordings | SSH and RDP sessions replay in the browser, commands are listed with the blocked one marked |
| Saved passwords | not in the API answers, not found as plain text in the database |
| Change the password | the new password works after a restart, the old one is refused. Starting without `login.txt` changes nothing and prints no password |
| Backup | copy of the data folder started in a new place: sign-in, machines and recordings are there, and a connection with the saved password works |
| Restart, stop, kill | `docker stop` 0.9 seconds, exit code 2 (the server ends on SIGTERM without a handler). Sign-in works after restart and after `docker kill` and start |
| Outbound connections | browser: the NAS and `cdn.casbin.org` (logo). With that address blocked only the logo is missing, signing in and an SSH session still work. Server: no outside connection in 40 seconds of watching while idle |
| Memory | about 40 MB after the start, 90 MB with an RDP session open, about 350 MB after a 200 MB upload in the browser (x86_64) |

## Notes for users and reviewers

- The browser loads the Casvisor logo and the language flags from the project's CDN `cdn.casbin.org`. The address is
  built into the upstream web pages. The description and the README say so.
- Sessions are recorded by default, which is the purpose of a bastion host. Recordings are kept until they are deleted.
- Over plain HTTP browsers do not give web pages the clipboard, so copy and paste work best behind an HTTPS reverse proxy.
- Websites as machines and the remote browser need extra setup (a wildcard domain or Chromium) and are not part of this package.
- Data: `DockerAppData/plainkit-casvisor` (`db`, `recordings`, `work`, `login`).
- License: Apache-2.0. The icon was drawn for this package and is not the Casvisor logo.
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues
