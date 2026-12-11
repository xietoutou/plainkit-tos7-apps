# Christmas Community 1.42.1 for TOS 7: test report

Package: `plainkit-christmas-community` (x86_64 and aarch64). Images: `wingysam/christmas-community:1.42.1` (the
upstream project's official multi-arch image on Docker Hub, unmodified) and `alpine:3.25.0` (Docker official image).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directory is owned by 1000:1000, then the images are pulled, created and started. The app was opened from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- Two containers, both `user: 1000:1000`, read-only root filesystem, all capabilities dropped, `no-new-privileges`:
  - `plainkit-christmas-community-secrets` (alpine): on the first start writes a random session key to
    `secrets/session_secret` (mode 600) and a random administrator password to `login/admin-password.txt`
    (mode 644, readable with File Manager), then idles.
  - `plainkit-christmas-community`: exports `SECRET` from `secrets/session_secret` and runs the upstream start
    command `node built/manager.js` unchanged. `/tmp` is a tmpfs and `HOME` points to it. Healthcheck: `curl` on
    `http://127.0.0.1:3000/login`.
- First administrator: upstream lets whoever opens `/setup` first create the administrator. On a NAS anybody on the
  network could do that before the owner, so on the first start a small background step in the app container waits
  for the server, posts `/setup` once over 127.0.0.1 with the username `admin` and the generated password, and writes
  `data/.plainkit-setup-done`. After that `/setup` redirects (302) for everybody. If the database already has users
  (reinstall with data kept) nothing is posted.
- Session key: without `SECRET` upstream writes `secret.txt` with mode 644 next to the data. With `SECRET` set from
  the secrets container no such file is written, and the key survives reinstalls so people stay signed in.
- `UPDATE_GPD=false`: upstream otherwise runs `npm update` of its product-page parser every hour, which needs a
  writable app folder and downloads code at runtime. `UPDATE_CHECK=false`: no request to GitHub for new versions.
  `DB_EXPOSE_PORT` is empty, so the PouchDB HTTP API (port 8080 upstream) is not started; only port 3000 listens.
- Memory after the tests: about 165 MB.

## Results

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` (both architectures) | check passed |
| Start-up | both containers healthy about 10 seconds after start; `id` in the app container is `uid=1000 gid=1000`; writing to the root filesystem fails; all data files are owned by 1000; `secrets/session_secret` is mode 600 and there is no `secret.txt` |
| First administrator | the log shows `plainkit: administrator admin created`; `/setup` then returns 302 |
| Sign-in | a wrong password shows "Invalid username or password"; `/admin-settings` without a session redirects to `/login`; `admin` with the password from `login/admin-password.txt` opens the wishlists page |
| Wish list | added "Wool scarf, dark green", "Board game: Ticket to Ride" and the link `https://example.com/` (screenshot 02) |
| Invite | Admin Settings > Add User "bob" opens the user page with a confirmation link valid for 7 days (screenshot 04). The link is a path (`/confirm-account/...`), so the description tells the admin to send the full address with the NAS IP and port |
| Second user | bob opened the link, set a password and signed in; the wishlists page lists both users |
| Pledge | bob opened admin's list and pledged the scarf: it is struck through with an Unpledge button for bob (screenshot 03). admin's own list shows no pledge and no name, so the surprise is kept |
| Uninstall + reinstall (data kept) | admin signs in with the same password, the three items and bob are still there, bob's browser session is still valid (same session key), no second `/setup` |
| Outbound requests | adding an item by link makes the server fetch that page to read name, price and picture (supported sites list in the app). The hourly parser update and the GitHub version check are off. Listed in the description. |

## Notes for users and reviewers

- The description (`important`) explains:
  - where the first password is (`login/admin-password.txt`) and that it can be changed under Profile;
  - how to add people (Admin Settings > Add User, then send the full `http://NAS-IP:18112/confirm-account/...`
    address, valid 7 days);
  - that adding an item by link makes the NAS open the shop page, and that update checks are off;
  - that the interface is in English;
  - plain http on the LAN, and VPN or HTTPS reverse proxy for internet access.
- Data: `DockerAppData/plainkit-christmas-community` (`data`, `secrets`, `login`).
- License: AGPL-3.0. The icon is the upstream logo (`src/static/img/logo.png`) redrawn as SVG with the same shapes
  and colours on a white rounded square (27 elements, under 4 KB).
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues
