# Ultimate CA Manager 3.9 for TOS 7: test report

Package: `plainkit-ultimate-ca-manager` (x86_64 and aarch64). Image, used unmodified and pulled from Docker Hub for
amd64 and arm64:

- `neyslim/ultimate-ca-manager:3.9`: Ultimate CA Manager 3.9 (https://github.com/NeySlim/ultimate-ca-manager,
  AGPL-3.0), the image published by the author on Docker Hub: a Python (Flask, gunicorn) backend with the built web
  interface, a scheduler process and a plain HTTP listener for the PKI endpoints, OpenSSL 3.5 and SoftHSM 2. It runs
  as its own user `ucm` (uid 1000).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the image is pulled, created and started. The app was used from
another machine through the host's LAN IP, the way users open it on a NAS. All CAs and certificates are made-up test
data (`tools/ucm_test.py seed`: "Example Home Lab Root CA", `nas.example.lan`, `old-printer.example.lan`).

## Packaging notes

- One container, `plainkit-ultimate-ca-manager`. Port 18197 is the HTTPS web interface and API, port 18198 the plain
  HTTP listener for devices (CRL, OCSP, CA certificates). Both have the same number inside the container
  (`UCM_HTTPS_PORT=18197`, `HTTP_PROTOCOL_PORT=18198`, `UCM_HTTP_PORT=18198`): UCM writes the CRL and OCSP addresses
  into the certificates it issues from the host name the browser used and its own port, with the upstream ports
  (8443/8080) inside they pointed to `http://NAS-IP:8080/...`, which the NAS does not publish (found in the test,
  fixed this way). With `HTTP_PROTOCOL_PORT` set, the HTTP port field in Settings has no effect.
- Runs as `1000:1000` with a read-only root file system, all capabilities dropped and `no-new-privileges`, `/tmp`,
  `/run` and `/var/log/ucm` on tmpfs (the log is `data/ucm.log`, `/var/log/ucm` stays empty in this setup). The start
  command sets `umask 077`: database, log, keys and folders are owner-only (600/700), the public HTTPS certificate is
  644 (upstream).
- The web interface is HTTPS only (upstream, gunicorn always serves TLS). Upstream makes a self-signed certificate on
  the first start (`CN=ucm.local`, one year). The App Center opens `https://NAS-IP:18197` (`scheme` in app.json, the
  build script writes it into the path), the browser warning is explained in the description. The start command
  removes the certificate when it expires within a day, is self-signed and has the subject of the upstream generator
  (`O=Ultimate Certificate Manager, OU=IT`), so upstream makes a new one. A certificate applied in Settings is never
  touched.
- Sign-in. Upstream seeds the first administrator from `INITIAL_ADMIN_USERNAME` / `INITIAL_ADMIN_PASSWORD` when no
  account exists (no forced change for a given password). The start command (`/bin/bash` and Python of the image):
  - writes `login/admin-password.txt` (mode 644: `Username: admin`, `Password: Ucm-` and 24 random hex characters,
    and a note on how to change it) when the file is missing, and passes both to upstream;
  - stops with "PlainKit: login/admin-password.txt needs a Username line (3 to 64 letters, digits or . _ -) and a
    Password line (12 to 128 characters, no spaces)" when a line is missing or wrong (the container then restarts
    until the file is fixed);
  - when the database exists and the file differs from the last applied one (sha256 of both lines in
    `data/.plainkit/applied`): sets the password of that account with UCM's own hash function
    (`utils.password_hash.hash_password`, PBKDF2-SHA256), unlocks it, turns off TOTP, backup codes and the passkey as
    second factor and ends its sessions (`session_version` + 1, its rows in `user_sessions` deleted). An unknown
    username changes nothing ("PlainKit: there is no account nobody, nothing changed") and UCM starts normally.
- `UCM_DB_ENCRYPTION_KEY` (the key for SMTP, LDAP, SSO, webhook and deploy credentials stored in the database) comes
  from `config/plainkit-db-encryption.key`, 32 random bytes created once, with `UCM_REQUIRE_DB_ENCRYPTION_KEY=true`.
  Without it upstream warned at every start that it derives the key from `data/.machine-key` and a salt in its source.
- SoftHSM: the configuration in the image is readable by group `softhsm` only, so the token could not be created as
  uid 1000. The start command writes the same settings (tokens in `data/softhsm/tokens`) to `/tmp/softhsm2.conf` and
  sets `SOFTHSM2_CONF`: "SoftHSM token 'UCM-Default' initialized".
- `UCM_BACKUP_ENABLED=true` (upstream default): the upstream entrypoint copies the database before a migration.
- Health check: `curl -fsk https://127.0.0.1:18197/health` (curl of the image), start period 180 s for slower ARM
  models.

## Results (x86_64)

- Fresh install: healthy after 10 to 15 s (pull excluded), `id`: uid=1000(ucm) gid=1000. The log shows "PlainKit: new
  password in login/admin-password.txt", "PlainKit: new key for the stored integration secrets in
  config/plainkit-db-encryption.key", "SoftHSM token 'UCM-Default' initialized", "Admin user created: admin" and
  "Master key created at /etc/ucm/master.key". No warning about the database encryption key. The package's compose
  file and the tested one are identical (paths aside).
- On the first start only, the second process logs "SoftHSM token 'UCM-Default' was created anew: ... its PIN is kept
  in case that token is restored": both processes register the new token, the second one takes it over with the
  same PIN (upstream code `hsm_service.py`), there are no keys yet. It does not appear on later starts.
- Anonymous API calls (`GET /api/v2/cas`, `certificates`, `users`, `settings/general`, `system/backups`,
  `POST /api/v2/cas`): 401. Wrong password and unknown username: 401 "Invalid credentials". The file password: 200
  with a CSRF token. A signed-in POST without the CSRF header: 403. A changed session cookie: 401. After logout: 401.
- PKI (`tools/ucm_test.py seed`): root CA (EC P-256, 10 years) created, OCSP turned on for it, two server
  certificates issued (RSA 2048, one year, SAN `nas.example.lan`, `files.example.lan`), one revoked (superseded).
  On port 18198: the CA certificate (`/ca/<id>.pem`), the CRL (`/cdp/<id>.crl`, one revoked entry, issuer the test
  CA) and OCSP: `openssl ocsp` answers "good" for the valid certificate and "revoked, Reason: superseded" for the
  other, "Response verify OK" for both. The issued certificates contain
  `http://172.21.78.227:18198/cdp/<id>.crl` and `OCSP - URI:http://172.21.78.227:18198/ocsp`.
- Browser (LAN address, certificate warning accepted): the sign-in form with the file credentials opens the
  dashboard (2 certificates, 1 revoked), Authorities (the test CA), Certificates with the details of
  `nas.example.lan`, CRL / OCSP ("OCSP responder: running") and Settings (HTTP Protocol Port 18198, ACME public port
  18197). The page loads nothing from other sites. A dismissible note asks for support on Ko-fi (link only).
- Restart: stop in about 2.4 s (exit 0), healthy again after 10 s, the file password signs in, 1 CA and 2
  certificates, no PlainKit line (nothing to do). The SoftHSM warning above does not come back.
- Password changed in the file while a browser session was open and TOTP was marked on for the account (set in the
  database for the test): "PlainKit: password of admin set from login/admin-password.txt, second factors off,
  sessions ended". In the database `mfa_enabled`, `totp_confirmed` and the TOTP secret are cleared,
  `failed_logins` 0, `session_version` 1. The saved session gets 401, the old password 401, the new one signs in
  with all data. Another restart changes nothing.
- Password of 5 characters: the container stops with the PlainKit line above and restarts until the file is fixed.
- Username `nobody`: "PlainKit: there is no account nobody, nothing changed", UCM starts, an existing session still
  works.
- File deleted, restart: a new file (mode 644, Username admin, 28-character password) is written and applied to the
  account, the previous password gets 401.
- Self-signed HTTPS certificate replaced by a copy that expires in 3 hours (same subject): "PlainKit: the
  self-signed HTTPS certificate expires, upstream makes a new one", upstream generates a new one valid for a year
  and serves it. A self-signed certificate with another subject that expires in 3 hours is kept ("Using existing
  certificates").
- Uninstall (data kept) and install again: healthy after 10 s, the password signs in, 1 CA and 2 certificates.
- Secrets: the three passwords used and the database encryption key appear neither in the container log nor in
  any file of the data folder except where they belong (the key in its own file, the password in the login file).
- Runtime: uid/gid 1000, CapEff 0, three processes (gunicorn master and worker, scheduler), about 400 MB of memory
  in use, CPU near 0 % idle. No established outgoing connection in six samples over 30 s. The scheduler checks
  api.github.com for a new release at most every 20 hours (said in the description and the privacy note).

## Results (aarch64, QEMU on x86_64)

- Image `arm64`, `uname -m` aarch64, uid=1000(ucm), CapEff 0. Healthy after about 6 minutes under emulation, with
  the same PlainKit, SoftHSM and admin lines as on x86_64.
- API checks: the same answers as on x86_64 (401 for anonymous, wrong password and forged cookie, 403 without
  CSRF, 200 with the file password).
- PKI: root CA, two certificates, one revoked, CRL with one entry, OCSP "good" and "revoked" with "Response verify
  OK", addresses on port 18198.
- Browser: sign-in, dashboard, Authorities, Certificates with details, CRL / OCSP and Settings open (slow under
  QEMU), nothing loaded from other sites.
- Password changed in the file, restart: stop in 19.6 s under emulation (exit 0), "PlainKit: password of admin set
  from login/admin-password.txt, second factors off, sessions ended", the old password gets 401, the new one signs
  in. Memory about 280 to 430 MB.
- The aarch64 run used the compose file before two later changes, both tested on x86_64: health check start period
  60 s to 180 s, and the subject match for the certificate renewal (OpenSSL 3.5 prints `O=` without spaces).

## Notes for users (also in the description)

- The browser warns about the self-signed certificate. It can be replaced in Settings > HTTPS with a certificate
  from the user's own CA.
- Issued certificates point to the NAS address used in the browser when the CA was created, a Protocol Base URL in
  Settings sets a host name instead. OCSP is turned on per CA.
- `config/master.key` must be backed up with the data, without it the private keys cannot be decrypted.
- UCM shows new releases from GitHub, it never installs them (refused in Docker). Updates come from the App Center.
