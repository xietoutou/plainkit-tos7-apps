# ejabberd 26.09 for TOS 7: test report

Package: `plainkit-ejabberd` (x86_64 only: `ejabberd/ecs:26.09`, the image published by ProcessOne on Docker Hub,
is built for amd64 only, and `busybox:1.37.0-musl`). The images are used unmodified (ejabberd: GPL-2.0-or-later).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directories are owned by 1000:1000, then the images are pulled, created and started. The web admin was
opened from another machine through the host's LAN IP over plain HTTP, and an XMPP client library (slixmpp) on
another machine connected to the client port, the way chat apps reach a NAS.

## Packaging notes

- Two containers, both as `user: 1000:1000`, read-only root filesystem, all capabilities dropped,
  `no-new-privileges`:
  - `-secrets` (busybox): creates the Erlang cookie and `login/admin-password.txt` with the user
    `admin@home.arpa` and a random 20-character password (mode 644, readable with File Manager), then waits.
  - the app: `ejabberd/ecs:26.09` with `/tmp` as tmpfs (with exec, the start script runs a copy of ejabberdctl
    from there).
- The image's `ejabberdctl` refuses to run as any user other than its own `ejabberd` (uid 9000). The start
  script runs a copy in `/tmp` with that check removed, nothing else changed.
- First start: `config/ejabberd.yml` is written for the XMPP domain `home.arpa` (the name reserved for home
  networks, RFC 8375), with:
  - port 5222 for chat apps (published as 18149), STARTTLS required,
  - port 5280 (published as 18148) with the web admin, BOSH and WebSocket,
  - the account from the login file as the only admin in the ACL,
  - in-band registration only from the server itself (accounts are added by the admin), server-to-server off,
    HTTP file upload, the file transfer proxy, STUN/TURN, MQTT, SIP and push off (they need more ports or an
    address reachable from outside).
  A self-signed certificate for `home.arpa` is made with openssl into `config/server.pem`.
- The Erlang distribution (epmd 4369 and the node port) listens on 127.0.0.1 only, so only `ejabberdctl` inside
  the container can reach it.
- After the server is up, the account from the login file is registered if it does not exist.
- Password reset: a file `reset-admin-password` in the login folder makes the next start set that account's
  password to the one in the file (`change_password`) and disconnect its sessions (`kick_user`). If the account
  does not exist it is registered. Then the marker is removed.
- Healthcheck: `ejabberdctl status`.
- Outbound connections: none (server-to-server is off).

## Results

- Fresh install: the log shows `PlainKit: wrote config/ejabberd.yml`, `made a self-signed certificate` and
  `registered admin@home.arpa with the password from login/admin-password.txt`. Both containers healthy, the
  server runs as uid 1000. Listening ports: 5222 and 5280 on all addresses, 4369 and the node port on 127.0.0.1
  only.
- Web admin: `/` and `/admin/` answer 401 without credentials and with a wrong password, 200 with
  `admin@home.arpa` and the file password. `/bosh` and `/websocket` answer with their info pages.
- Accounts: `alice` and `bob` were registered in the web admin under Virtual Hosts, home.arpa, Users.
- Chat (slixmpp from another machine, host LAN IP, port 18149): alice and bob sign in over TLS. A message from
  alice reached bob. A message sent while bob was offline was delivered when bob connected again. A wrong
  password is refused (authentication failed), in-band registration from a client is refused (`forbidden`).
- On a raw connection the server offers STARTTLS as `<required/>` and PLAIN authentication without TLS answers
  `encryption-required`.
- Password change in the web admin (user page): the new password works, the old one is refused (401).
- Reset file: after the restart the log shows `PlainKit: the password of admin@home.arpa was reset to the one in
  login/admin-password.txt`, the marker is removed, the file password works and the changed one is refused.
- With the admin account deleted, a restart registers it again.
- Reinstall (containers removed and created again with the same data): no new install, admin, alice and bob are
  kept and chat works.
- The log shows a warning that no CAPTCHA is configured. It is harmless: registration from clients is off.
- Memory: about 100 MB when idle. The image is about 39 MB to download (78 MB unpacked).

Screenshots (1366x860): `01-users.png` (web admin, users of home.arpa), `02-user.png` (a user's page with
password change and sessions), `03-statistics.png` (statistics of the virtual host).
