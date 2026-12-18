# Fast Note Sync 3.7.0 for TOS 7: test report

Package: `plainkit-fast-note-sync` (x86_64 and aarch64). Image, used unmodified and pulled from Docker Hub for amd64
and arm64:

- `haierkeys/fast-note-sync-service:3.7.0`: the official image of the Fast Note Sync service (Apache-2.0), published
  by the upstream author. Alpine with the Go server and the embedded web interface (WebGUI).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the image is pulled, created and started. The app was used from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. The vaults and notes in
the screenshots were made for the test.

## Packaging notes

- One container, `plainkit-fast-note-sync`, port 18187 to 9000.
- It runs as `1000:1000` with all capabilities dropped, `no-new-privileges` and a read-only root file system
  (`/tmp` as tmpfs). The image runs as root by default, nothing in the app needs it.
- Data: `config/` (config.yaml), `storage/` (SQLite database, uploads, search index, logs, `.plainkit/`) and
  `login/` (the sign-in file).
- Sign-in: upstream starts with open registration, `admin-uid: 0` (every user is an administrator) and the fixed
  share token key `fns`. The start command:
  - on the first start lets the app write its default `config.yaml` (with a random `auth-token-key`) in a
    throwaway folder under `/tmp`, so nothing reaches the real database, and copies it to `config/`;
  - writes `login/admin-password.txt` with the user `admin` and a random password when the file is missing, and
    then also sets a new random `auth-token-key`, which signs everyone out;
  - replaces the default share token key `fns` with a random one;
  - once (marker `storage/.plainkit/admin-created`): starts the app with a copy of the config that listens only on
    `127.0.0.1:9101` with registration on, registers `admin` (uid 1) with a random throwaway password, stops it;
  - sets `register-is-enable: false` and `admin-uid: 1`;
  - checks the file (a Password line of at least 10 characters, otherwise the container stops with a message) and
    sets that password with the app's own `reset-password` command, then starts the app.
- Health check: `GET /webgui/` with curl (part of the image).

## Results (x86_64)

- Fresh install: healthy after about 10 s (pull excluded). The log shows the PlainKit line about the new password.
  `config.yaml` has `register-is-enable: false`, `admin-uid: 1`, a random share token key and a random
  `auth-token-key`. The package's compose file and the tested one are identical (paths aside).
- Without sign-in: `/api/user/info` and `/api/notes` answer code 307 "Not logged in". Registration through
  `/api/user/register` answers code 410 "User registration is closed".
- The file password signs in (uid 1, `admin@nas.local`), the token works for the API.
- In the browser at the LAN address: sign-in page, dashboard, vaults, note list and a note open. Two vaults and five
  notes made through the REST API are shown, folders and the flat list work, a note with a wiki link renders. All
  requests of the pages go to the NAS address only (recorded with Playwright).
- Restart: stop about 0.5 s (exit 0), healthy again after 8 s, the token from before and the password still work.
- Own password written into the file: works after a restart, the old password is refused.
- Invalid file (a 5-character password): the container stops with "PlainKit: login/admin-password.txt needs a
  Password line (at least 10 characters)" and starts again once the file is fixed.
- Password reset: after deleting the file and restarting, a new password is written, the new password works, the old
  password is refused and the old token answers "Session expired".
- Logs (container and `storage/logs`): no password.
- Memory: about 40 MB.
- Outbound at start: a version check to api.github.com (with cnb.cool as fallback), as described in the app's
  privacy note.

## Results (aarch64, QEMU)

- Fresh install: healthy after 15 s under emulation, image arm64, `uname -m` aarch64.
- The file password signs in, registration answers 410, `register-is-enable: false`, `admin-uid: 1`, the
  `admin-created` marker is set. Memory about 120 MB under emulation.

## Screenshots

1. `01-sign-in.png`: sign-in page.
2. `02-vaults.png`: two vaults and the Obsidian authorization list.
3. `03-notes.png`: the note list of a vault.
4. `04-note.png`: a note opened in the browser.
