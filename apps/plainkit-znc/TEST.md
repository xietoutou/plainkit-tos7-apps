# ZNC 1.10.3 for TOS 7: test report

Package: `plainkit-znc` (x86_64 and aarch64: `znc:1.10.3-slim`, the Docker official image, published for both on
Docker Hub). The slim variant has the core and the C++ modules without the Perl, Python and Tcl module support
(142 MB instead of 526 MB). The image is used unmodified (ZNC: Apache-2.0).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directories are owned by 1000:1000, then the image is pulled, created and started. The web interface and
the IRC port were used from another machine through the host's LAN IP, the way users reach a NAS. For the IRC
tests an Ergo IRC server (`ergochat/ergo`) ran as a separate test container next to ZNC. It is not part of the
package.

## Packaging notes

- One container, `user: 1000:1000`, read-only root filesystem, all capabilities dropped, `no-new-privileges`,
  `/tmp` as tmpfs. ZNC runs under the image's `tini`, the way the image's own launch script starts it.
- The image's entrypoint only changes the owner of `/znc-data` when it runs as root and then starts ZNC, which
  expects the configuration to be made beforehand with `znc --makeconf` in an interactive terminal. The package's
  start script writes it on the first start instead:
  - one listener on port 8080 (published as 18144) for both the web interface and IRC clients, IPv4, without TLS
    (the NAS address is not known in advance for a certificate, and it is meant for the home network),
  - the global modules `webadmin` and `fail2ban`,
  - an administrator account with the user name and password from `login/admin-password.txt`. On the first start
    the file is created with `admin` and a random 20-character password (mode 644, readable with File Manager).
    The password is stored in `znc.conf` as ZNC's salted SHA-256 hash (`Method = SHA256`, random 20-character
    salt), not in clear text. The user modules `chansaver` and `controlpanel` are loaded.
- After that ZNC owns `znc.conf` and rewrites it when settings change in the web interface.
- Password reset: a file `reset-admin-password` in the login folder makes the next start (before ZNC runs) replace
  the password block of the account named in the file with a new hash of the file password and set it to admin.
  If no account with that name exists, an administrator account with that name is added. Then the marker is
  removed. Networks, channels and the other settings of the account are left as they are.
- Outbound connections: only the ones to the IRC servers that the user adds. None seen from the web interface in
  the browser.

## Results

- Fresh install: healthy after about 10 s, the container runs as uid 1000. Log: `PlainKit: created the ZNC
  configuration with the administrator admin ...`, then ZNC loads `webadmin`, `fail2ban`, the user `admin` and
  binds port 8080.
- Web interface over plain HTTP from another machine: login with `admin` and the file password works, Manage Users
  lists `admin`. No console errors.
- Network: under Your Settings, Add Network a network `homelab` with the server `testircd 6667` (no SSL) was added.
  ZNC connected to the test server at once (the server logged the client `nasuser`).
- IRC client (a small socket client) to the NAS address, port 18144, with the password
  `admin/homelab:<password>`: it got the server's welcome (001) through ZNC, joined `#nas` and sent a message,
  then disconnected. A second user on the IRC server wrote "are the backups done?" in `#nas` while the client was
  away. On the next connection ZNC rejoined the client to `#nas` and played back the buffer: `Buffer Playback...`,
  the message with its time, `Playback Complete.`
- Wrong password: an IRC login with a wrong password got `464 Invalid Password`. The fail2ban module then refused
  further connections from that address for about a minute, IRC (`reconnecting too fast`) and web alike.
- Password change in Your Settings: the new password works for IRC.
- Reset file: log `PlainKit: the password of admin was reset to the one in login/admin-password.txt`, the marker is
  removed, the file password works and the changed one is refused (`464`). The network `homelab` was still
  configured. With the User line changed to a name that does not exist, the reset added that account as an
  administrator and ZNC loaded it.
- Reinstall (container removed and created again with the same data): no new configuration, the users and the
  network are kept.
- Memory: about 5 MB with one network connected. The data folder is under 100 KB.

Screenshots (1366x860): `01-user.png` (Your Settings), `02-network.png` (network settings with its server),
`03-traffic.png` (traffic info).
