# Fidus Writer 4.1.23 for TOS 7: test report

Package: `plainkit-fidus-writer` (x86_64 and aarch64: `fiduswriter/fiduswriter:4.1.23`, the official image published by
the project on Docker Hub for amd64 and arm64). The image is used unmodified (Fidus Writer: AGPL-3.0).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the image is pulled, created and started. Fidus Writer was used from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. The document and the drawn
image in the screenshots were made for the test.

## Packaging notes

- One container, `1000:1000`, read-only root file system, all capabilities dropped, `no-new-privileges`. `/tmp` is a
  tmpfs with `exec` (the JavaScript build runs `npx pnpm` from there). Port 18176 is Fidus Writer's own server
  (Granian).
- `PROJECT_PATH=/data`: database, uploaded images, settings and the built web app are all in `data/`.
- Settings: the start script writes `data/configuration.py` (replaced only when its content changes):
  - `SECRET_KEY` from `data/secret-key.txt`, created once with 50 random bytes. Upstream's base settings contain a
    fixed key.
  - `DEBUG = False`, `ALLOWED_HOSTS = ["*"]` (opened by IP or host name), listen on all interfaces.
  - `REGISTRATION_OPEN = False`, `SOCIALACCOUNT_OPEN = False`, `ACCOUNT_EMAIL_VERIFICATION = "optional"` (there is
    no mail server, accounts added by the administrator can sign in at once).
  - `AXES_IPWARE_META_PRECEDENCE_ORDER = ["REMOTE_ADDR"]`: upstream reads `X-Forwarded-For` first for the
    brute-force lock, there is no proxy in front here.
  - Plugins: Books, Citation import, Pandoc export (all part of the image).
  - `data/custom-settings.py`, if the user creates it, is read last (for example SMTP settings).
- Sign-up: upstream checks `REGISTRATION_OPEN` only in its own sign-up view. The allauth view at
  `/api/account/signup/` still created accounts with sign-up "closed" (found in the test: an account was created
  and signed in). The package adds an account adapter (`data/plainkit_signup.py`, subclass of upstream's adapter)
  whose `is_open_for_signup` follows `REGISTRATION_OPEN`, which closes every sign-up path.
- Account: before the server starts, while `login/admin-password.txt` does not exist, a random password is set with
  Django (`fiduswriter shell`): on a new install the superuser `admin` is created (with a verified e-mail address
  `admin@fidus.local`), later `admin` or the only superuser gets a new password and its sign-in lock is cleared.
  The password is passed in an environment variable of that one command, the file is written with mode 644. If the
  step fails the container exits and is restarted, the server never runs without the file.
- JavaScript build: the image ships no built web app. On the first start Fidus Writer installs its JavaScript
  packages (pnpm, from registry.npmjs.org) into `data/.transpile` and builds the app with Rspack, upstream's
  maintenance page is served meanwhile. Upstream decides whether to rebuild by hashing the plugins' package.json
  files in Python set order, which differs in every process because of hash randomisation, so every start
  rebuilt (and needed the registry). The start script creates a random `PYTHONHASHSEED` once per install
  (`data/hash-seed.txt`) and keeps it, so later starts skip the install and the build.
- Health check: `GET /api/user/signup/` must return the real page (contains "Sign Up"), the maintenance page does
  not count.
- Stop: the start script forwards `SIGTERM` to the server as `SIGINT`, which stops Granian cleanly.

## Results (x86_64)

- Fresh install: first start ready in about 28 s (520 npm packages downloaded, build 3.5 s), healthy, password file
  written. Process uid 1000. Data folder about 810 MB, most of it the JavaScript packages.
- Sign-in page: no sign-up link. Sign-in as `admin` with the file password works.
- Sign-up closed: `/api/user/signup/` and `/api/account/signup/` show "Sign Up Closed", form and JSON posts with a
  valid CSRF token create no account (user list unchanged).
- Documents: created a document, typed title and text (real-time editor over WebSocket), reopened: kept. Uploaded
  an image on the Images page: stored in `data/media/images` with a UUID name plus an AVIF thumbnail. Export to
  DOCX and LaTeX (zip) downloaded.
- Users: the administrator added `alice` in the admin site (User, Users, Add). alice signs in, sees no documents and
  no images of admin, opening admin's document shows "You do not have access to this document", `/admin/`
  redirects her to the admin sign-in.
- Without a session: the document list API redirects to sign-in. Images open only with their UUID URL, `/media/`
  and its folders give 404 (no listing).
- Brute force: 5 wrong passwords for alice with a different forged `X-Forwarded-For` each time: the 5th answer is
  429 and the correct password is refused afterwards (lock for one hour, upstream setting).
- Restart, kill (`docker kill` + start) and reinstall (`down` + `up`, data kept): ready in about 10 s, no
  reinstall or rebuild of the JavaScript, documents, users, images, secret key and password file kept.
- Offline: container recreated and started without any network: starts and serves (no download needed).
- Recovery: admin locked by 6 wrong passwords, password file deleted, restart: a new password is written, it works
  at once (lock cleared), the old one is refused.
- Memory: about 340 MB after a normal start, about 730 MB right after the first build, up to about 1.5 GB while
  building.
- Browser requests: none left the NAS on the sign-in page, document list, editor, Images page and exports. The
  built JavaScript mentions unpkg.com only in an error text of MathLive and cdn.paddle.com only in the payment
  plugin, which is not enabled.

## aarch64

The arm64 image was installed with the same package under QEMU user emulation on the same host, because no arm64
NAS was available.

- The container runs arm64 code (`uname -m` aarch64). First start: npm packages downloaded in about 1 minute, the
  Rspack build took 44 s, ready after about 9.5 minutes in total (QEMU is much slower than a real arm64 CPU).
  Healthy, `login/admin-password.txt` written.
- Sign-up closed on both paths (form posts create no account). In the browser: sign-in as admin, new document,
  text typed, reloaded: kept.
- Restart: no reinstall or rebuild of the JavaScript, ready again after about 3 minutes under emulation.
- Memory under emulation: about 730 MB.

## Outside services

- registry.npmjs.org: JavaScript packages on the first start and on the first start after an app update (no user
  data).
- Only when used: citation search in Crossref, DataCite, GESIS, Europe PMC or Zenon. E-mail only with SMTP settings
  added by the user (otherwise invitation, password reset and feedback mails are only noted in the log, without
  content).

## Notes for users

- Sign in as `admin` with the password from `login/admin-password.txt`. Add people at `/admin/` under User, Users,
  Add.
- The first start and the first start after an update need internet and take from half a minute to several minutes.
- Lost password: delete the file and restart the app.
