# Nowen Note 1.6.5 for TOS 7: test report

Package: `plainkit-nowen-note` (x86_64 and aarch64: `cropflre/nowen-note:v1.6.5`, the official image published by the
project on Docker Hub for amd64 and arm64, with `nginxinc/nginx-unprivileged:1.31.7-alpine3.24`). The images are used
unmodified (Nowen Note: GPL-3.0).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the images are pulled, created and started. Nowen Note was used from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. The notes and the drawn
image in the screenshots were made for the test, the guide notes are the ones upstream adds for every new account.

## Packaging notes

- Both containers run as `1000:1000` with a read-only root file system (`/tmp` is a tmpfs), drop all capabilities and
  set `no-new-privileges`. Only nginx is published (port 18175), the app port 3001 stays on the internal network.
- Default password: upstream creates the account `admin` with the password `admin123` on the first start. The start
  script runs the app (upstream entry point, under tini), waits for `/api/health` and, while
  `login/admin-password.txt` does not exist, sets a random password with the upstream tool
  `backend/dist/cli/reset-admin-password.js --username admin --password-stdin --no-force-change` and writes the file
  (mode 644). The app health check passes only when the file exists, and nginx starts only after that, so
  `admin123` is never reachable from the network. On a first install a failure stops the app (it is restarted and
  tries again).
- Recovery: deleting the file and restarting sets a new password for `admin`. If the administrator was renamed and
  is the only administrator, the tool is run without `--username` and resets that account, the file says so. If
  neither works, the file explains it and the app runs on with the old password.
- Registration: upstream lets anyone register until an administrator turns it off. On the first start the same step
  stores `auth_allow_registration = 0` with `INSERT OR IGNORE`, so a choice made later under Settings, Users is kept.
- nginx sets `X-Real-IP` and replaces `X-Forwarded-For` with the client address, so the sign-in rate limit cannot be
  dodged with a forged header. WebSocket upgrade is passed (real-time editing), bodies up to 200 MB are streamed,
  read timeout 3600 s.
- `--no-force-change`: the API marks a reset password as "must change", but the web app does not ask for it, so the
  flag only made the account inconsistent. Users can change the password under Settings, Security.

## Results (x86_64)

- Fresh install: both containers healthy in 10 s, `login/admin-password.txt` written, the app logs the reset of
  `admin`. Processes: uid 1000.
- Sign-in: `admin` / `admin123` 401, the file password 200. `POST /api/auth/register` 403 (registration disabled),
  the sign-in page shows "Public registration is disabled by the admin".
- Rate limit: wrong passwords with a different forged `X-Forwarded-For` each time still get 429 after 8 attempts.
- Browser: created a note and typed text, reloaded, the text is kept. Inserted an image (Insert Image, file chooser):
  stored under `data/attachments/YYYY/MM`, shown at 640 px, kept after reload. The attachment link is signed with an
  expiry: with the signature it opens (200), the bare path without it 404.
- Users: the administrator created `alice` through the user API. alice signs in (200), sees only her own guide notes,
  gets 404 for the administrator's note and 403 for `/api/users`. Without a session `/api/notes` 401.
- Restart, kill (`docker kill` + start) and reinstall (`down` + `up`, data kept): healthy each time, all notes, alice,
  the attachments, `.jwt_secret`, the password file and the registration setting kept. No password reset on
  reinstall (the file exists).
- Recovery: password file deleted + restart: a new password is written, it works and the old one is refused. With
  `admin` renamed to `boss` and the file deleted: `boss` is reset and the file names "the only administrator
  account (renamed)". A second administrator could not be created through the API (it needs a sudo step), so the
  "several administrators" branch only writes the explanation and was not reached.
- Memory: app about 78 MB, nginx about 2 MB.
- No outgoing connections from the app container while signing in, editing notes, inserting images and opening
  tasks, files and settings (checked with `ss`). The app announces itself on the LAN by mDNS (log line, used by the
  desktop and mobile apps to find the server).

## aarch64

The arm64 images were installed with the same package under QEMU user emulation on the same host, because no arm64
NAS was available.

- Both images resolved to arm64 (`uname -m` aarch64). Healthy, `login/admin-password.txt` written.
- Sign-in with the file password 200, `admin123` 401, registration 403, rate limit 429 after 8 wrong passwords. In
  the browser a note was edited and the text was kept after reload.

## Outside services

- None at start-up.
- Only when used: the AI provider the user adds (OpenAI-compatible, Ollama and others), WebDAV / email / S3 targets
  the user configures, videos embedded in a note (loaded by the browser), the community plugin catalog (read by the
  server) and calendar holiday updates (read by the browser), both from raw.githubusercontent.com, and the version
  check when the About or download page is opened (api.github.com and github.com, no user data).

## Notes for users

- Sign in as `admin` with the password from `login/admin-password.txt`. Change it under Settings, Security (the file
  is not updated then).
- Registration is off. The administrator adds people under Settings, Users, and can turn registration on there.
- Lost password: delete the file and restart the app.
