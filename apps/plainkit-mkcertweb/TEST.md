# mkcert Web UI 5.0.1 for TOS 7: test report

Package: `plainkit-mkcertweb` (x86_64 and aarch64). Images, used unmodified and pulled from Docker Hub for amd64 and
arm64:

- `jeffcaldwellca/mkcertweb:5.0.1`: the official mkcert Web UI image (GPL-3.0), published by the author. It
  contains Node.js 24, the app and the `mkcert` program.
- `nginxinc/nginx-unprivileged:1.31.7-alpine3.24`: NGINX's official unprivileged image, in front of the app.

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the images are pulled, created and started. The app was used from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. The certificate in the
screenshots is for the made-up names `nas.home.arpa`, `*.nas.home.arpa` and `192.168.1.20`.

## Packaging notes

- Two containers: `plainkit-mkcertweb` (the app) and `plainkit-mkcertweb-web` (nginx, port 18184 to 8080). The app
  has no port on the NAS.
- Both run as `1000:1000` with all capabilities dropped, `no-new-privileges` and a read-only root file system
  (`/tmp` as tmpfs). Nothing in the app needs root.
- Data: `certificates/` (certificates and keys), `data/`, `config/` (`settings.json` from the Settings page), `ca/`
  (`CAROOT`: `rootCA.pem` and `rootCA-key.pem`), `login/`.
- Sign-in: upstream has no sign-in unless `ENABLE_AUTH=true`. With it, upstream generates a random password at
  every start and prints it in the log unless one is set. Here `ENABLE_AUTH=true` is always set (the environment wins
  over `settings.json`). The start command writes `login/admin-password.txt` with the user `admin` and a random
  password when the file is missing, and at every start reads the user and password from it (a password of at least
  10 characters is required, otherwise the container stops with a message). The password is passed to the app only
  in the environment of the app's own process, not in the container's configuration, and is never logged. The app
  hashes it with bcrypt at start. `SESSION_SECRET` is random at each start. Upstream keeps sessions in memory, so a
  restart signs everyone out anyway.
- Upstream's Content-Security-Policy ends in `upgrade-insecure-requests`. Over plain HTTP at an address other than
  localhost, browsers then load the page's CSS and scripts over HTTPS, which fails, and the page stays unstyled and
  does nothing (upstream's README lists this). nginx passes the same policy without that one directive. All other
  headers are passed unchanged.
- `TRUST_PROXY=1`: the app takes the client address for its rate limits from the last `X-Forwarded-For` entry, which
  nginx sets to the address it was reached from (it replaces any header the client sent). Upstream's default trusts
  any private address, so on a LAN every client could choose the address it is counted as.
- Node as process 1 ignores SIGTERM (upstream installs no handler), so stopping took the full 30 s timeout. The
  shell stays process 1, starts node, passes TERM/INT on and exits with node's exit code: stopping now takes
  under 1 s. If node dies, the container exits and Docker restarts it.
- `hostname: plainkit-mkcertweb`: mkcert names the root CA after user and host, so the CA is called
  `mkcert node@plainkit-mkcertweb` instead of carrying a random container ID.
- The image ships no root CA (upstream removed the shared one in 4.0.0), so each install makes its own with
  "generate" on the Root CA page. "install" on that page cannot add the CA to the trust store of the container (no
  root, read-only file system). The app reports that and offers the download, which is how it is meant to be used
  on a server.
- Health checks: app `GET /api/health`, nginx `GET /api/health` through the proxy.

## Results (x86_64)

- Fresh install: both containers healthy after 10 s (pull excluded). The log shows "new password for admin in
  login/admin-password.txt". The package's compose file and the tested one are identical (paths aside).
- Without sign-in: `/` redirects to `/login`, `/api/certificates` and the root CA download answer 401, creating a
  SCEP challenge answers 403. `GET /scep?operation=GetCACaps` answers 200: the SCEP protocol address is public by
  design, and enrollment needs a one-time challenge password that only a signed-in user can create.
- In the browser at the LAN address: the login page is styled (the stylesheet loads), a wrong password shows the
  error, the file password signs in. Root CA page: "generate" creates the CA (`mkcert node@plainkit-mkcertweb`, 10
  years), `mkcert-rootCA.pem` downloads. Quick generate with `nas.home.arpa *.nas.home.arpa 192.168.1.20`: the
  certificate is listed, valid 821 days, and `openssl x509 -ext subjectAltName` shows the two DNS names and the IP
  address. The settings page opens. The only browser console messages are "Cross-Origin-Opener-Policy header has
  been ignored" (browsers ignore that header over plain HTTP).
- Restart: stop 0.8 s, healthy after 8 s, the old session is signed out, the same password works, the CA is kept.
- Password reset: after deleting the file and restarting, a new password is written, the old one is refused, the
  new one works.
- Own password written into the file (`MyOwnPass-2026`): works after a restart. A 5-character password in the file:
  the container stops with "login/admin-password.txt needs a User line and a Password line (at least 10
  characters)", and starts again once the line is fixed.
- `settings.json` with `"auth": {"enabled": false, ...}` and `"server": {"trustProxy": true}`: sign-in stays on
  (anonymous 401) and the file password still works.
- Rate limit with a different forged `X-Forwarded-For` on each try: attempts 6 and 7 answer 429, and the right
  password from the same client is refused with 429 too, so a client cannot get around the limit (5 tries in 15
  minutes, upstream's default. A restart clears it).
- Node killed inside the container: the container restarted by itself and was healthy again.
- Logs: no password and no private key (the CA certificate, which is public, is printed when it is made).
- Memory: app 34 to 54 MB, nginx 3 MB.

## Results (aarch64, QEMU)

- Fresh install: both containers healthy after 10 s, images arm64.
- Same browser test at the LAN address: sign-in, CA generated, `mkcert-rootCA.pem` downloaded, certificate for
  the two names and the IP address generated (checked with openssl), settings page open.

## Screenshots

1. `01-sign-in.png`: sign-in page.
2. `02-certificates.png`: the generated certificate in the list with its overview.
3. `03-root-ca.png`: Root CA page after "generate".
4. `04-certificate-files.png`: certificate and private key files of the certificate.
