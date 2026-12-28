# duplistatus 1.6.0 for TOS 7: test report

Package: `plainkit-duplistatus` (x86_64 and aarch64). Image, used unmodified and pulled from Docker Hub:
`wsjbr/duplistatus:1.6.0` (the project's own image for amd64 and arm64, duplistatus: Apache-2.0).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the image is pulled, the container is created and started. duplistatus
was used from a browser outside the Docker host's network, through the published port over plain HTTP. Backup
reports came from a real Duplicati 2.4.2.1 (`duplicati/duplicati:2.4.2.1-beta`, used only for the test) that backed
up a test folder with `--send-http-json-urls=http://<host>:18254/api/upload`.

## Packaging notes

- One container: the Next.js server on port 9666 (published as 18254) and the cron service on 127.0.0.1:9667
  (not published), started by the image's own `docker-entrypoint.sh` under its `tini`. `user: 1000:1000` (the image's
  `node` user), all capabilities dropped, `no-new-privileges`, read-only root file system. Writes go to `data/`
  (`/app/data`), `login/`, a `/tmp` tmpfs and a tmpfs for the Next.js cache. Bridge network.
- Default password. Upstream creates `admin` / `Duplistatus09` (a published password) on the first start and asks
  for a change at the first sign-in. Here the first start runs the server bound to 127.0.0.1 inside the container
  only, waits until the database and the admin user exist, sets a random 20-character password with upstream's own
  `/app/admin-recovery`, stops that server and then starts normally. So the published password is never reachable
  from the network. The password is written to `login/admin-password.txt` (644, for File Manager). The step runs
  once (marker `data/.plainkit-initialized`), so deleting the password file later changes nothing.
- Notifications. Upstream's default is ntfy to the public server `https://ntfy.sh/` with a random topic, switched on
  for every backup, so backup warnings would go to a public service as soon as a Duplicati reports. Here the first
  start leaves the ntfy server address empty (upstream's sender refuses to send without one), so nothing is sent
  until the owner enters a server in Settings, NTFY. The random topic is kept. Email is off until SMTP is set.
- `umask 077` before the server starts: the database (bcrypt hashes, settings), the WAL files and the logs are 600
  (upstream's defaults are 644). The image's own key file stays 0400.
- Password reset: a file named `reset-admin-password` in the `login` folder makes the next start run
  `/app/admin-recovery admin <password from the file>` and delete the marker.
- `TZ=UTC`: upstream shows times in the browser's time zone, `TZ` is only used by the logs and some notification
  texts. Daily summaries use the time zone saved in Settings.
- Health check: the image's own `GET /api/health`, plus the first-start marker, so the app is reported healthy only
  when it is reachable from outside with its final password. Start period 300 s.

## Results (x86_64)

| Check | Result |
|---|---|
| TOSAppSelfTestingTool `-c` | check passed (x86_64 and aarch64 packages) |
| Start-up | fresh install healthy after about 10 seconds. `id`: `uid=1000(node)`, CapEff 0, writing to `/app` fails (read-only), network mode bridge. Log: "PlainKit: first start, preparing the database", "admin password written to login/admin-password.txt, ntfy server left empty" |
| First password | database: `admin`, `must_change_password` 0. Browser from the LAN IP: wrong password "Invalid username or password", the file password opens the dashboard (screenshot 01). `Duplistatus09` is rejected |
| Duplicati reports | two failed and two successful runs of the test Duplicati arrived through `/api/upload`: dashboard with 1 server, 1 job, 4 runs, sizes (screenshot 01), backup history with Success and Fatal rows (screenshot 02) |
| Anonymous access | `/api/users` and `/api/configuration/notifications` answer 401. `/api/upload`, `/api/summary` and `/api/lastbackup` are open by upstream design (Duplicati and dashboard widgets use them). API keys and the IP allowlist can protect them (Settings), this is in the description |
| Notifications | Settings shows "NTFY Notifications (Disabled)", the NTFY URL field is empty (screenshot 04, the grey `https://ntfy.sh/` is only the placeholder), Send Test Message is disabled. No request to ntfy.sh in the whole test |
| Password change | changed in the user menu, Change Password: the new one works, the file password is rejected |
| Password reset | `login/reset-admin-password` created, restart: the log shows "the password of admin was reset", the marker is deleted, the file password works and the changed one is rejected |
| Password file deleted | `login/admin-password.txt` deleted, restart: the password hash in the database is unchanged and the first-start step does not run again |
| File modes | `data/backups.db`, `-wal`, `-shm`, `logs/application.log`: 600. `.duplistatus.key`: 400. `login/admin-password.txt`: 644 |
| Secrets | the password is not in `docker logs`, the application log or `docker inspect` |
| Stop / restart | `docker stop` takes about 2.6 s. Upstream's own entrypoint ends with exit code 141: its cleanup kills its `tee` and then writes to it (the same with the unmodified upstream image). Data is safe: SQLite replays the WAL on the next start. `docker kill` + start answers after 3 s. Uninstall (down) and reinstall (up) with the data kept: no first start again, the 4 runs and the password are kept |
| Memory | about 133 MB at rest. Image: about 308 MB |
| Browser | no requests to other hosts (dashboard, backup page, settings, users, logs). The page error "Invalid or unexpected token" in the console also appears with the unmodified upstream image |
| Outbound | 120 s of sampling the container's TCP connections after a restart: none to other hosts. Server side, by code and in Settings, Duplicati Versions: the release list of Duplicati is read from api.github.com at start and daily at 03:00 UTC (no data sent), disclosed in the description |

## aarch64

The arm64 image (`docker image inspect` reports arm64) was installed the same way under QEMU user-mode emulation
(binfmt) with the same compose file: healthy after 35 s (emulation is much slower than real hardware), and port
18254 answered 200 at once. `uname -m` aarch64, uid 1000, CapEff 0. First start: the password file was written, the
admin password is not the default (`must_change_password` 0), the ntfy server is empty, the database is 600. The
browser signed in with the file password and `Duplistatus09` was rejected. A report from the test Duplicati arrived
through `/api/upload` and appeared in `/api/summary`.

## Notes for users and reviewers

- The description (`important`) explains the sign-in as `admin` with the password file, the password change and the
  reset marker, how to point Duplicati at `/api/upload`, that the three report APIs are open and how to protect them,
  that ntfy is off until a server is entered, that email needs SMTP, and the GitHub release check.
- Data: `DockerAppData/plainkit-duplistatus` (`data`, `login`).
