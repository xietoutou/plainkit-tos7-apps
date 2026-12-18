# Glass Keep 1.0.22 for TOS 7: test report

Package: `plainkit-glass-keep` (x86_64 and aarch64: `nikunjsingh/glass-keep:1.0.22`, the official image published by
the project on Docker Hub for amd64 and arm64). The image is used unmodified (Glass Keep: MIT).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the image is pulled, created and started. Glass Keep was used from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. The notes and the drawn
picture in the screenshots were made for the test.

## Packaging notes

- One container, `1000:1000`, read-only root file system, all capabilities dropped, `no-new-privileges`, `/tmp` as
  tmpfs. Port 18178 is the Node.js server, which serves the web app and the API.
- Data: `data/notes.db` (SQLite with accounts and notes, images are stored inside the notes), `data/jwt-secret.txt`
  and, once the AI assistant was used, `data/ai-models`.
- Session key: upstream signs sessions with the fixed key `dev-secret-please-change` when `JWT_SECRET` is not set.
  The start script creates a random key once (48 bytes, mode 600) and passes it to the server.
- Account: upstream needs `INITIAL_ADMIN_USERNAME` and `INITIAL_ADMIN_PASSWORD` on a new install and ignores them
  once accounts exist. While `login/admin-password.txt` does not exist, the start script creates a random password
  and writes the file (mode 644). On a new install the server then creates the administrator `admin` with it. On an
  existing install the password of `admin`, or of the only administrator, is replaced with bcrypt directly in the
  database (`better-sqlite3` and `bcryptjs` from the image) and its `token_version` is raised, which signs out its
  open sessions. If that step fails the container exits and is restarted, the server never runs without the file.
  The password is never printed and is not in the container configuration (only in the environment of the server
  process).
- Sign-up: `ALLOW_REGISTRATION=false` (upstream default). The administrator can switch it on in the Admin Panel,
  upstream keeps that switch in memory only, so it is off again after a restart.
- Stop: the start script runs the server as a child process and forwards `SIGTERM`, so `docker stop` takes less than
  a second.
- Health check: `GET /api/health`.

## Results (x86_64)

- Fresh install: healthy after about 5 s, process uid 1000, password file written, log shows only "Initial
  administrator created". No password in the log.
- Sign-in in the browser as `admin` with the file password: notes view. Created text notes, checklists and a note
  with an image, colors, tags and pins (screenshots). The menu at the top right has the Admin Panel.
- Sign-up closed: `POST /api/register` answers "New account creation is currently disabled", the public setting
  reports `allowNewAccounts: false`.
- Session key: a token signed with upstream's fixed key is refused (401).
- Users: the administrator created `alice` through the Admin Panel API. alice sees no notes of admin, updating or
  deleting admin's note gives 404, the admin user list and the admin settings give 403.
- Without a session: the notes API gives 401.
- Brute force: after 30 sign-in attempts within 15 minutes the answer is 429, also with a different forged
  `X-Forwarded-For` for every attempt (proxy headers are not trusted), and the correct password is refused until
  the window is over. The secret-key sign-in is limited the same way.
- Restart, kill (`docker kill` + start) and reinstall (`down` + `up`, data kept): notes kept, the old session token
  still works, password file and session key unchanged. `docker stop` took 0.5 s.
- Recovery: password file deleted, restart: a new password is written, it works, the old password and the old
  session token are refused, alice can still sign in, no password in the log.
- AI assistant: the first question downloaded the model (Qwen3.5 0.8B, 532 MB, into `data/ai-models`) and answered
  from the notes in 12 s, a second question took 1 s. The local llama.cpp server runs inside the read-only container
  and stops after 60 s without questions.
- Memory: about 33 MB after the start, about 515 MB while the AI model is loaded, about 130 MB for the Node.js
  process after the model was unloaded.
- Outside connections: the browser made no request outside the NAS on the sign-in page, notes view, note editor and
  Admin Panel. The server opened no connection except the model download from huggingface.co after the first AI
  question.

## aarch64

The arm64 image was installed with the same package under QEMU user emulation on the same host, because no arm64
NAS was available.

- The container runs arm64 code (`uname -m` aarch64), uid 1000. Healthy after about 20 s, password file written.
- Sign-in as `admin` with the file password works, sign-up refused (403), a note created through the API is kept
  after a restart.
- AI assistant: model download and the first answer from the notes in 126 s under emulation (the arm64 llama.cpp
  server works).

## Outside services

- huggingface.co: only when a user has turned on the AI assistant and asks the first question (model file, no
  notes are sent).

## Notes for users

- Sign in as `admin` with the password from `login/admin-password.txt`. Add people in the Admin Panel (menu at the
  top right). Passwords need at least 12 characters.
- Lost password: delete the file and restart the app.
