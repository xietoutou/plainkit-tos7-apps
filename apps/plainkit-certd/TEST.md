# Certd 1.48.0 for TOS 7: test report

Package: `plainkit-certd` (x86_64 and aarch64). Image, used unmodified and pulled from Docker Hub for amd64 and arm64:

- `greper/certd:1.48.0`: the official Certd image (AGPL-3.0), built by the Certd project with GitHub Actions
  (`.github/workflows/release-image.yml`) from https://github.com/certd/certd. It contains the Node.js server, the web
  interface and the bundled plugins, with SQLite as database.

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the image is pulled, created and started. The web interface was used
from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. The pipeline in the
screenshots was made for the test (example domains, a placeholder API token, never run).

## Packaging notes

- One container, `plainkit-certd`. Port 18189 to 7001 (web interface and API). The image also starts an HTTPS
  listener on 7002 with a self-signed certificate; it is turned off (`certd_https_enabled=false`), the NAS serves
  the app over HTTP like its other apps.
- It runs as `1000:1000` with all capabilities dropped, `no-new-privileges` and a read-only root file system
  (`/tmp` as tmpfs for uploads and the pnpm store). The image runs as root by default, nothing in the app needs it.
  `data/` (database, files, runtime dependencies) and `logs/` are the only written paths. `TZ=UTC` (the image sets
  Asia/Shanghai).
- Runtime dependencies: Certd installs some cloud SDKs with pnpm on first use into `data/.runtime-deps`. Tested
  with the two-factor setup, which needs `otplib`: installed in about 3 s from registry.npmjs.org and working,
  without root and with the read-only root file system.
- Sign-in: upstream creates the user `admin` with the password `123456` (and a disabled user `readonly`). The start
  command:
  - writes `login/admin-password.txt` with the user `admin` and a random password when the file is missing;
  - checks the file (a User line and a Password line of at least 10 characters, otherwise the container stops with
    a message);
  - when the user and password in the file are new or changed (a hash is kept in `data/.plainkit/applied`): starts
    Certd with `certd_koa_hostname=127.0.0.1` (the web port is not reachable from outside) and the upstream reset
    mode `certd_system_resetAdminPasswd=true`, which sets user 1 to `123456`, removes its two-factor setting and
    turns the login captcha off; stops it when the reset is logged; starts it again on 127.0.0.1 normally, signs in
    with `123456`, sets the password from the file through `/api/mine/changePassword`, checks that it signs in, then
    stops it and starts Certd normally. If any step fails the container stops with a message.
- Health check: `GET /health/readiness`, addressed by the host name: while the password is applied Certd listens on
  127.0.0.1 only, so the container is not reported healthy before the real start.
- Upstream behaviour kept as is: Certd makes a new token key at every start (everyone is signed out), self
  registration is off, the `readonly` user is disabled by an upstream migration.

## Results (x86_64)

- Fresh install: healthy after 15 s (pull excluded, with the password step). The log shows the PlainKit lines about
  the new password and that it was applied. The package's compose file and the tested one are identical (paths
  aside). Only 7001 listens (plus Docker's DNS on 127.0.0.11).
- Without sign-in: the pipeline API answers 401. `admin`/`123456` is refused, `readonly`/`123456` is refused (user
  disabled), self registration is refused ("self registration is disabled").
- The file password signs in on the API and the web interface.
- In the browser at the LAN address: sign-in page (switched to English), the pipeline editor, the Lego certificate
  step and the plugin list. Requests of the pages go to the NAS address, plus icons from api.iconify.design. While
  the pages are open the server fetches `https://app.handfree.work/certd/info.json` (product notice) and the latest
  release from api.atomgit.com. The robot button opens the project's online assistant (weknora.handfree.work), the
  Sync Plugin Market button contacts the project's plugin server. These are listed in the privacy note.
- A custom pipeline with a Lego certificate step was created and saved.
- Restart: stop about 1 s (exit 0), healthy again after about 8 s, no password step, data kept.
- Own password written into the file: applied at the next start (healthy after about 12 s), the new password works,
  the old one and `123456` are refused, old tokens are refused, the pipeline is kept.
- Invalid file (a 5-character password): the container stops with "PlainKit: login/admin-password.txt needs a User
  line and a Password line (at least 10 characters)" and starts again once the file is fixed.
- Password reset: after deleting the file and restarting, a new password is written and applied, the new password
  works, the previous one is refused.
- Container removed and created again (`down`/`up`): healthy after 8 s, the password and the pipeline are kept.
- Logs: no password from the file. `logs/app.log` keeps the upstream reset line, which names the temporary
  `123456` that is replaced right after (while the app listens on 127.0.0.1 only).
- Memory: about 95 MB.

## Results (aarch64, QEMU)

- Fresh install with the arm64 image under QEMU: healthy after 125 s (three starts of Node.js under emulation),
  `uname -m` aarch64, user `node` (1000).
- The PlainKit lines show the new password and that it was applied. `admin`/`123456` and `readonly`/`123456` are
  refused, the file password signs in, the pipeline API answers 401 without sign-in, self registration is refused.
- The web interface works the same (sign-in, pipeline editor, plugin market).
- Memory: about 250 MB under emulation.

## Screenshots

1. `01-sign-in.png`: sign-in page.
2. `02-pipeline.png`: a pipeline in the editor.
3. `03-certificate-step.png`: the Lego certificate step with domains, DNS provider and its token variable.
4. `04-deploy-plugins.png`: the plugin list (certificate, host, CDN, panel and cloud plugins).
