# FlexGet 3.22.23 for TOS 7: test report

Package: `plainkit-flexget` (x86_64 and aarch64: `flexget/flexget:3.22.23`, the official image of the FlexGet
project on Docker Hub for amd64 and arm64). The image is used unmodified (FlexGet: MIT).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directories are owned by 1000:1000, then the image is pulled, created and started. FlexGet was used from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. A small local web server
on the LAN served two RSS feeds and the files they link to.

## Packaging notes

- One service, `user: 1000:1000`, all capabilities dropped, `no-new-privileges`, read-only root file system,
  `/tmp` as a 64 MB tmpfs, port 5050 published as 18164. The image runs FlexGet as root by default, nothing in it
  needs root: the package starts `flexget daemon start` directly as uid 1000.
- First start: a short Python step writes `login/admin-password.txt` (user `flexget`, random password, mode 644),
  a starter `config/config.yml` (the `web_server` block for the web UI, `tasks: {}` and a commented example) and
  `config/timezone` (`UTC`). Existing files are never overwritten.
- Password: FlexGet keeps the web UI password as a hash in its database and sets it with `flexget web passwd`. The
  start step runs that command only when the password in the login file changed (a SHA-256 marker in
  `config/.plainkit-login`, mode 600). FlexGet refuses weak passwords (zxcvbn score below 3) but exits with 0, so
  the step checks for "Updated password" and logs a clear message, the old password stays.
- Time zone: the first line of `config/timezone` is checked against `/usr/share/zoneinfo` (no `..`), otherwise UTC,
  and exported as `TZ` for schedules and log times.
- `config/.config-lock` is removed before the daemon starts. After a power cut the old lock names a PID that can
  exist again in the new container, the container is the only FlexGet using this folder.
- The deprecated `--autoreload-config` flag is not used (config reload is the default in 3.22).
- Health check: `GET /` of the web UI from inside the container (Python `urllib`, no extra tools).

## Results

| Test | Result |
|---|---|
| Fresh install: healthy after 15 s, process uid 1000, CapEff 0, NoNewPrivs 1, read-only root, only bind mounts (the image's `VOLUME /config` is bound) | PASS |
| Login file created (user flexget, random password, mode 644), starter config and timezone file created, password marker mode 600 | PASS |
| Anonymous: `/api/server/version/`, `/api/server/raw_config/`, `/api/server/config/`, `/api/tasks/`, `/api/history/` 401, `POST /api/tasks/execute/` 401, `PUT /api/user/` 401 | PASS |
| API login with the file's password 200, wrong and empty password 401. Browser login from the LAN IP works, a wrong password shows "Invalid username or password" | PASS |
| Task added through the config API (`POST /api/server/raw_config/`), reloaded live, run through `POST /api/tasks/execute/`: 3 entries accepted, 3 files in `downloads/`. Second run: 0 accepted, 3 rejected (already seen) | PASS |
| Web UI: Config editor edit + SAVE CONFIG writes `config/config.yml` and reloads it. Tasks page EXECUTE with a `series` task: 6 produced, 5 accepted (2 configured shows), files in `downloads/tv` (folder created by FlexGet). History, Log and Tasks pages show the run | PASS |
| Password changed in the login file (CRLF line ends) + restart: new password works, old one refused | PASS |
| Weak password (`abc123`) in the login file + restart: refused with a log message, the previous password still works | PASS |
| Restart without a change: `web passwd` not run again | PASS |
| `config/timezone` = Asia/Bangkok: log times in local time. Unknown name and `../../etc/passwd`: message in the log, UTC used | PASS |
| `docker kill` (lock file left with PID 1) then start: healthy, no lock error, login works | PASS |
| SHUTDOWN in the web UI (`/api/server/manage/` shutdown): container restarted by its restart policy, healthy again | PASS |
| Uninstall and reinstall with data kept: password, tasks, seen entries and history kept | PASS |
| Memory: about 165 MB | PASS |

## Outside services

FlexGet sends no usage data. Tasks contact only the feeds, sites and download clients in the config. The web UI
causes these requests, all listed in the package's privacy note: `/api/server/version` asks pypi.org for the newest
FlexGet version, the Series page looks up the names of configured shows on TheTVDB, Trakt and TVMaze, and the
browser loads the Material Icons font from fonts.googleapis.com. They were found by recording the browser's
requests and API calls on every page of the web UI.

## Notes for users

- Tasks are YAML in `config/config.yml`. Edit them on the Config page or with File Manager. A file with a YAML
  error keeps the app from starting after a restart, the log then names the line.
- Without a `schedules` block every task runs once an hour.
- The `download` plugin saves into the app's `downloads` folder. Download clients on the NAS (Transmission,
  qBittorrent, Deluge, ...) are reached at the LAN address of the NAS, not `localhost`.
- To change the web UI password, edit `login/admin-password.txt` and restart the app. Use a long password, FlexGet
  refuses weak ones.
