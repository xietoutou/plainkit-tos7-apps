# Apache HertzBeat 1.9.1 for TOS 7: test report

Package: `plainkit-hertzbeat` (x86_64 and aarch64). Image, used unmodified and pulled from Docker Hub for amd64 and
arm64:

- `apache/hertzbeat:1.9.1`: the official Apache HertzBeat image (Apache-2.0), published by the Apache HertzBeat
  project. It contains a Java 25 runtime, the server with its built-in collector and the web UI.

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the image is pulled, created and started. The app was used from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. The monitors in the
screenshots watch the app itself (its web page and its collector port), so no outside host appears.

## Packaging notes

- One container, `plainkit-hertzbeat`, port 18185 to 1157. The collector port 1158 (used only by separately
  installed remote collectors) is not published. The built-in collector runs all checks.
- It runs as `1000:1000` with all capabilities dropped, `no-new-privileges` and a read-only root file system
  (`/tmp` as tmpfs). Nothing in the app needs root.
- Data: `data/` (H2 database with monitors, settings and alerts, `history.duckdb` with the metric history,
  `.plainkit/jwt-secret`), `logs/`, `ext-lib/` (extra JDBC drivers, added to the class path), `login/`.
- Sign-in: upstream ships the accounts `admin`, `tom`, `guest` and others with fixed passwords in `sureness.yml`
  (admin's is `hertzbeat`), and signs its tokens with a fixed secret in `application.yml` that is the same in every
  install, so anyone could make a valid token. Here the start command:
  - writes `login/admin-password.txt` with the user `admin` and a random password when the file is missing, and
    then also makes a new token secret, which signs everyone out;
  - keeps a random 64-byte token secret in `data/.plainkit/jwt-secret` (made once, kept across restarts) and passes
    it to the app as `SURENESS_JWT_SECRET`;
  - writes a `sureness.yml` that holds only the one account from the file (user and password are checked: a user
    name of letters, digits and `._@-`, a password of at least 10 characters, no single quote, otherwise the
    container stops with a message);
  - places that `sureness.yml` in `/tmp` ahead of the jar on the class path, because the app reads
    `config/sureness.yml` from the class path before the copy inside its jar. All files written by the start
    command are in `/tmp` (RAM) or in the volumes.
- Upstream's web pages load a Matomo statistics script from `analytics.apache.org`. The start command makes a copy
  of the web pages in `/tmp/dist` (links to the original files, a cleaned `index.html` without the Matomo block) and
  points the app at it. The container stops with a message if the script were still there.
- Logs are written to `logs/` instead of a directory inside the container.
- Stopping: Spring waits 30 s per shutdown phase, so a stop took 43 s. With
  `SPRING_LIFECYCLE_TIMEOUT_PER_SHUTDOWN_PHASE=5s` a stop takes 11 s (the rest is upstream's own wait for its
  alert aggregation and the databases closing cleanly). `stop_grace_period` is 60 s.
- `-Xms128m -Xmx512m` and `-XX:+ExitOnOutOfMemoryError`, so the container restarts instead of hanging if Java runs
  out of memory.
- Time: the container runs in UTC. HertzBeat shows times in the time zone set under Settings, System Configuration
  (kept in the database). Until it is set, times are shown in UTC.
- Health check: `GET /` answers 200.

## Results (x86_64)

- Fresh install: healthy after 20 s (pull excluded). The log shows the PlainKit line about the new password in
  `login/admin-password.txt`. The package's compose file and the tested one are identical (paths aside).
- Without sign-in: `/api/monitors`, `/api/alerts`, `/api/summary`, `/api/config/system` and the MCP endpoint
  `/api/mcp` (GET and POST) answer 401.
- Upstream's default `admin` / `hertzbeat` is refused (401). A token signed with upstream's fixed secret is refused
  (401). The same token signed with the secret of this install is accepted (control).
- In the browser at the LAN address: the sign-in page opens and the file password signs in (a wrong password is
  refused by the API). A website monitor (`http://plainkit-hertzbeat:1157/`) and a port monitor (port 1158) were added: both
  Up, response time about 5 ms, charts and history fill. The dashboard opens. The time zone was set to
  Asia/Bangkok (System Configuration, here through its API): the times shown then match the clock.
- All requests of the page go to the NAS address only (recorded with Playwright, no request to
  `analytics.apache.org`).
- Restart: stop 11 s (exit 143), healthy again after 18 s, the token from before still works, monitors, history
  and time zone are kept.
- Password reset: after deleting the file and restarting, a new password is written, the old password and the old
  token are refused (401), the new password works.
- Own password written into the file: works after a restart. User renamed to `boss` in the file: `boss` signs in,
  `admin` is refused.
- Invalid file (a 5-character password, a password with a single quote, a user name with a space): the container
  stops with a PlainKit message naming the file, and starts again once the file is fixed.
- Logs: no password and no token secret.
- Memory: about 1.1 GB (Java heap up to 512 MB, the rest native memory, mostly DuckDB).

## Results (aarch64, QEMU)

- Fresh install: healthy after about 4 minutes under emulation, image arm64.
- Same checks: anonymous 401, default password refused, forged token refused, file password works, port monitor
  Up, metric history written to `history.duckdb`, no errors in the log.

## Screenshots

1. `01-sign-in.png`: sign-in page.
2. `02-monitors.png`: the two monitors, both Up.
3. `03-monitor-detail.png`: the website monitor with its response time chart.
4. `04-dashboard.png`: dashboard.
