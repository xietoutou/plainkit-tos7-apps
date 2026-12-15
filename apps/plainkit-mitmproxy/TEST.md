# mitmproxy 12.3.1 for TOS 7: test report

Package: `plainkit-mitmproxy` (x86_64 and aarch64: `mitmproxy/mitmproxy:12.3.1`, the official image of the mitmproxy
project on Docker Hub for amd64 and arm64). The image is used unmodified (mitmproxy: MIT).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directories are owned by 1000:1000, then the image is pulled, created and started. The web UI and the
proxy were used from another machine through the host's LAN IP, the way users use them on a NAS.

## Packaging notes

- One service, `user: 1000:1000` (the image's own `mitmproxy` user), read-only root file system, `/tmp` as tmpfs,
  all capabilities dropped, `no-new-privileges`. The image's entrypoint (which runs `usermod` and `gosu` as root)
  is replaced by a start script that runs `mitmweb` directly.
- Ports: web UI 8081 published as 18159, HTTP(S) proxy 8080 published as 18160.
- Login: mitmweb normally prints a random token to the console on every start. On the first start the package
  writes `login/admin-password.txt` (readable with File Manager) with a random web UI password and a random proxy
  user and password. The start script checks them (web UI password at least 12 characters, proxy user letters,
  digits and `_ . @ -`, proxy password at least 12 characters without `:`) and stops with a clear `PlainKit:`
  message in the log otherwise. The web UI password is passed to mitmweb only as an argon2 hash (`web_password`),
  and the proxy login as a bcrypt htpasswd file in `/tmp` (`proxyauth=@...`), so no plain password appears on the
  command line. `Proxy password: off` turns the proxy login off for devices that cannot send one.
- mitmproxy keeps `block_global` on (its default): the proxy only accepts clients with private network addresses.
- `mitmproxy/` is mitmproxy's configuration directory: the certificate authority is created there on the first
  start (public certificate files 644 for File Manager, private keys 600) and stays the same across restarts and
  reinstalls, so devices only have to trust it once. An optional `config.yaml` there takes more mitmproxy options.
- A small add-on in `/tmp` (written by the start script):
  - `plainkit_max_flows` (default 1000, 0 = no limit): mitmweb keeps every captured flow in memory with no upper
    limit, which would make memory grow without bound on a NAS that runs for months. The add-on drops the oldest
    finished, unmarked flows once the limit is reached.
  - The login page says the password is "printed in the console": the add-on points it to the login file instead
    (falls back to the original page if that fails).
- Health check: the static `/static/favicon.ico` of the web UI (no login needed, not logged).

## Results

| Test | Result |
|---|---|
| Fresh install: container healthy after 10 s, uid 1000, CapEff/CapBnd 0, NoNewPrivs 1, read-only root, no anonymous volumes | PASS |
| Login file created with random web UI password, proxy user `proxy` and random proxy password, mode 644 | PASS |
| Process command line shows only the argon2 hash and the htpasswd path, no plain password | PASS |
| Web UI without login: 403 login page, API `/flows` 403, wrong password / wrong bearer token 403 | PASS |
| Web UI login in a browser with the file's password: flow list loads, auth cookie set | PASS |
| Login page text points to `login/admin-password.txt` | PASS |
| Proxy without login and with a wrong password: 407, with the file's login: 200 | PASS |
| HTTPS through the proxy: verified with `mitmproxy-ca-cert.pem` from the data folder, fails without it | PASS |
| Requests to example.com, api.github.com, wikipedia.org, httpbin.org (200 and 404), registry.npmjs.org shown with headers and bodies | PASS |
| `http://mitm.it` through the proxy (certificate install page): 200 | PASS |
| `config.yaml` with `plainkit_max_flows: 5`: after 12 more requests only the newest 5 flows are kept | PASS |
| Changed web UI password and `Proxy password: off`, restart: new password works, old password and old session 403, proxy works without login, log says the proxy login is off | PASS |
| Web UI password too short / proxy user with a space: container stops with a `PlainKit:` message and restarts until fixed | PASS |
| Login file with Windows line endings (CRLF): read correctly | PASS |
| Uninstall and reinstall with data kept: certificate authority unchanged, login file kept | PASS |
| Memory: about 75 MB idle | PASS |

## Notes for users

- Captured flows are in memory only and are lost on restart. Use File > Save in the web UI to keep a capture.
- After every restart the web UI asks for the password again (mitmweb signs its login cookie with a new random key
  on every start).
- Other capture modes in the Capture tab (WireGuard, SOCKS, reverse proxy, local redirect) are not published by
  this package. Local redirect mode needs root and is not available.
