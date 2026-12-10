# CTFd 3.8.9 for TOS 7: test report

Package: `plainkit-ctfd` (x86_64 and aarch64), image `ctfd/ctfd:3.8.9` (official CTFd image, multi-arch,
Docker Hub).

Environment: Ubuntu 22.04, Docker 24.0.7 / Compose v2, install simulated the way the App Center does it
(data directory owned by 1000:1000, then pull, create, start). The web UI was opened from another machine
through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- One container, no database server: CTFd's supported SQLite backend (`DATABASE_URL=sqlite:////var/data/ctfd.db`)
  with one gunicorn worker, which suits small events on a NAS.
- The image runs as uid 1001 and keeps its application directory read-only for other users. Under
  `user: 1000:1000` two things therefore move to writable places:
  - the session signing key: the entrypoint wrapper creates `data/.ctfd_secret_key` (mode 600, 64 hex
    characters from Python `secrets`) on first start and passes it as `SECRET_KEY`, so it is random per
    install, never hard-coded, and survives restarts;
  - the filesystem cache, which CTFd writes to `/opt/CTFd/.data`: a tmpfs mount.
- Healthcheck: CTFd's own `GET /healthcheck` (the image has no curl or wget, so it uses Python's urllib).
- The admin account is created by CTFd's own setup wizard on first open; no default password exists.

## Results

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` (both architectures) | check passed |
| Container user | uid=1000 gid=1000 (no root, no privileged mode, no host network) |
| Start-up | healthy after about 35 s; database migrations run on start |
| Setup wizard | event name and description (screenshot 01), admin account in the Administration step (screenshot 02), finished; the admin is signed in |
| Admin | created a standard challenge "Warm-up: find the flag", 100 points, flag `flag{hello_nas}`, state Visible (screenshot 03) |
| Player | registered `player1`, created the team "Blue Team" (CTFd's default Team Mode), opened the challenge and submitted the flag: "Correct" (screenshot 04) |
| Scoreboard | Blue Team, 100 points (screenshot 05) |
| Uninstall / reinstall (data kept) | healthy again after 35 s; player and admin can still sign in, scoreboard and challenge kept; `data/` holds `ctfd.db` and `.ctfd_secret_key`, `logs/` the login, registration and submission logs |

Notes for users and reviewers

- The description (`important`) tells users to finish the setup wizard right after installing, because the
  first visitor creates the admin, and that the newsletter box in that step is ticked by default.
- Data: `DockerAppData/plainkit-ctfd/` with `data`, `uploads`, `logs`.
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues
