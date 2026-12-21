# LinOTP 4.0.1 for TOS 7: test report

Package: `plainkit-linotp` (x86_64 only). Image, used unmodified and pulled from Docker Hub:
`linotp/linotp:4.0.1` (the project's own image, published for amd64 only) (LinOTP: AGPL-3.0).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the image is pulled, the containers are created and started. LinOTP was
used from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. All user names,
tokens and PINs in the tests and screenshots were made up for this test.

## Packaging notes

- Two containers from the same image, both `1000:1000` (the image's own user is 999), read-only root file system, all
  capabilities dropped, `no-new-privileges`, `/tmp` and LinOTP's cache on tmpfs:
  - `plainkit-linotp-init` runs upstream's `linotp init all` on the first start (database, audit database, the token
    encryption key `data/encKey`, the audit signing keys) and `linotp init database` at later starts, writes the
    login file and sets the administrator, then idles.
  - `plainkit-linotp` on 18219, the only published port.
- Upstream's entrypoint first calls `doas` to install extra CA certificates as root, which cannot work without new
  privileges. The app container starts gunicorn directly with upstream's settings (one worker, gthread).
- Administrator: upstream's image makes a random password and prints it to the log. Here the helper writes
  `login/admin-password.txt` (644, Username `admin`, random password), adds that name as a LinOTP local administrator
  when missing and sets its password when the file changes. The password is passed on standard input, not on the
  command line. LinOTP derives the key that signs sign-ins with a new random salt at every start, so every restart
  signs out all browsers.
- `LINOTP_SESSION_COOKIE_SECURE=false`: the console is used over plain HTTP on the LAN. The audit database is named
  explicitly (`data/linotp.db_audit`, upstream's default) to silence a warning.
- `users/` is mounted read-only on `/users` for user lists in passwd format (Flatfile user source).

## Results (x86_64)

| Test | Result |
|---|---|
| Fresh install: both containers healthy 10 seconds after the start, uid 1000, CapEff 0, NoNewPrivs 1. Files in `data/` are 600, `encKey` 400 | PASS |
| `/` leads to `/manage/` (sign-in page). Sign-in with the login file works, a wrong password gets 401 | PASS |
| Anonymous: the admin, system, audit, monitoring and v2 APIs return 401. `/validate/check` answers without sign-in (its purpose) | PASS |
| Flatfile user source on `/users/users.txt` with four users, realm `home` as default: the users are listed | PASS |
| TOTP and HMAC tokens enrolled through the API and in the web console (QR code for authenticator apps shown) | PASS |
| `/validate/check`: PIN plus the current TOTP code is accepted. A wrong code, a wrong PIN and a user without a token are refused. The same code a second time is refused (replay). Wrong attempts raise the token's fail counter | PASS |
| Restart: healthy after 4 s, a browser session from before the restart gets 401 (sign in again), tokens still validate | PASS |
| Password changed in the file, restart: the new password works, the old one gets 401 | PASS |
| A different name in the file: that administrator is added, the first one stays | PASS |
| Invalid login file (password too short): the helper stops with the message. With the file fixed it is healthy again | PASS |
| No password, PIN or token secret in the container logs | PASS |
| `docker kill` then start: healthy after 4 s. Compose down and up: healthy after 4 s, tokens still validate. `docker stop` takes about 0.8 s, exit 0 | PASS |
| No connections from the containers during a 60 s watch | PASS |
| Browser: every request of the console goes to the LinOTP host only | PASS |
| Memory: LinOTP about 110 MB, helper under 4 MB. Image: 340 MB | PASS |
