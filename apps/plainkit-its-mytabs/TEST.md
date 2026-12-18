# It's MyTabs 1.8.0 for TOS 7: test report

Package: `plainkit-its-mytabs` (x86_64 and aarch64: `louislam/its-mytabs:1.8.0`, the official image published by the
project on Docker Hub for amd64 and arm64, with `nginxinc/nginx-unprivileged:1.31.7-alpine3.24`). The images are used
unmodified (It's MyTabs: MIT).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the images are pulled, created and started. It's MyTabs was used from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. The two practice tabs
("Root Fifth Octave Drill", "Octave Pump Warm-up") and the sine-tone audio file in the screenshots were made for the
test. The demo tab that upstream adds on the first start was deleted before the screenshots.

## Packaging notes

- Both containers run as `1000:1000` with a read-only root file system (`/tmp` is a tmpfs), drop all capabilities and
  set `no-new-privileges`. Only nginx is published (port 18174), the app port 47777 stays on the internal network.
  The upstream entry point (runs as root, `chown`, then `gosu`) is replaced by starting Deno directly as uid 1000.
- Deno cache: the image has no lock file (`"lock": false`) and resolves two npm packages again whenever a new
  container starts (`@hono/node-server`, `hono`), writing them into `/deno-dir`, which belongs to uid 1993 in the
  image. On the first start of an app version the start script copies `/deno-dir` (about 80 MB) to
  `cache/deno-1.8.0` and runs `deno run --allow-all --lock=cache/deno-1.8.0/deno.lock backend/main.ts` with
  `DENO_DIR` there. The first start fetches the two packages once, every later start and every recreated container
  uses the cached, locked versions. Tested: after `down` + `up` no download, and a container with `--network none`
  starts and serves.
- Account: upstream shows a setup page to whoever opens it first, and that person creates the only account. Before
  nginx opens the port, its start script asks the app `GET /api/is-finish-setup`. If the answer is `false` it creates
  `admin@mytabs.local` with a random password (`POST /register`, busybox wget) and writes
  `login/admin-password.txt` (mode 644). If the account cannot be created, nginx exits and is restarted, so the setup
  page is never reachable from the network. If the answer is `true` (account exists, file deleted) it does nothing.
- nginx refuses `POST /register` and `/api/auth/sign-up*` with 403 (the app refuses them as well once the account
  exists). WebSocket upgrade is passed for socket.io, bodies up to 500 MB are streamed (audio files).
- Health checks: a plain HTTP request to `/api/is-finish-setup` from bash (`/dev/tcp`, the image has no wget or
  curl), and the same address through nginx.

## Results (x86_64)

- Fresh install: both containers healthy in 10 s, `login/admin-password.txt` written, the app logs
  `First user created: admin@mytabs.local`. Processes: uid 1000.
- Sign-in with the file password 200, wrong password 401. Sign-up and `/register` through the port 403
  (also with `//` in the path).
- Access: tab list, tab, tab file, audio file and temp token without a session 400 "Not logged in". With a session:
  tab file 200, audio with `Range` 206. A file name with `../` is refused. After turning on Share to public the tab
  and its audio open without a session (upstream feature), the tab list still needs a session. Turned off again: 400.
- Browser: uploaded a MusicXML bass tab, it renders as TAB, plays with the MIDI synth and the cursor moves. Added an
  OGG audio file under Edit, Youtube & Audio files, selected it in the player: the audio element plays it
  (range requests). Favorites, recent tabs, search box, settings page open. Deleting a tab moves it to
  `data/tabs/deleted`.
- Optional AI tool (Mute Bass) on the 20 s audio: downloaded onnxruntime-node 1.27.0 from registry.npmjs.org and the
  Demucs model (131 MB) from huggingface.co into `data/`, finished in 28 s and wrote `*_muted-bass.ogg`. Memory of
  the app went up to 6.6 GB and stayed there until a restart (about 95 MB after). With the container limited to 3 GB
  the job was killed and the app restarted on its own, so the notes tell users that it needs about 7 GB free.
- Password file deleted + `down` / `up`: nginx starts, no new account, the old password still works. File restored.
- Restart, kill (`docker kill` + start) and reinstall (`down` + `up`, data kept): healthy in 4-6 s each time, sign-in
  works, tabs, password file, sign-in secret and lock file unchanged.
- Memory: app about 130 MB after start (without the AI tool), nginx under 3 MB.
- No browser requests left the NAS on the sign-in, tab list, player, edit and settings pages (no YouTube video added).

## aarch64

The arm64 images were installed with the same package under QEMU user emulation on the same host, because no arm64
NAS was available.

- Both images resolved to arm64 (`uname -m` aarch64). Healthy after 10 s (the app needs about 30 s under QEMU),
  `login/admin-password.txt` written.
- Sign-in 200, sign-up 403, tab upload through the API 200. In the browser the uploaded tab renders and plays. The AI
  tool was not run under emulation.

## Outside services

- First start of each app version: two npm packages from registry.npmjs.org (no user data). Later starts: none.
- Only when used: the YouTube player (youtube.com) in the browser for tabs with a YouTube video, and onnxruntime from
  registry.npmjs.org plus the AI model from huggingface.co the first time the separate / mute tool is used.

## Notes for users

- Sign in with `admin@mytabs.local` and the password from `login/admin-password.txt`. The app has one account and no
  function to change its password, so keep that file.
- YouTube videos may not play when the page is opened by an IP address (upstream tip), open it by host name.
- The separate / mute tool needs about 7 GB of free memory and keeps it until the app restarts.
