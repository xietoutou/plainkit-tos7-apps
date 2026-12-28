# AppGlance 1.0.0 for TOS 7: test report

Package: `plainkit-appglance` (x86_64 and aarch64). AppGlance is an original PlainKit app. Image:
`plainkit/appglance:1.0.0` on Docker Hub (amd64 and arm64), built from https://github.com/xietoutou/appglance
(MIT) on the official `python:3.15.3-alpine3.25` image. Python standard library only, no third-party packages,
no front-end libraries.

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the image is pulled from Docker Hub, the container is created and
started. AppGlance was used from a browser outside the Docker host's network, through the published port over
plain HTTP. Other apps on the same host stood in for NAS apps: two PlainKit App Center apps (Attic on 18173,
It's MyTabs on 18174) and, only for the test, a static web server (18300), ntfy (18302, also used as the
notification server) and Mailpit (SMTP 18303, web 18304, used as the mail server).

## Design notes

- One container, `user: 1000:1000`, all capabilities dropped, `no-new-privileges`, read-only root file system,
  bridge network. Writes go only to `data/` (SQLite database, files 600) and `login/` (password file 644, readable in
  File Manager). No Docker socket, no shared folders, no host network.
- Finding the apps: the container's default gateway is the NAS. AppGlance opens TCP connections to ports
  8000-19999 (the App Center range) plus 5443 and 8181 (TOS desktop) on that address only, then sends one HTTP(S)
  GET to each open port to read the status code and page title, and names it from its built-in catalog of App
  Center apps (port, name, help link). It never scans other hosts by itself.
- First start: a random 20-character administrator password (upper case, lower case, digits) is generated, stored
  as a scrypt hash and written to `login/admin-password.txt`. Then the first scan runs and every web app found is
  watched. Changing the password in the web interface rewrites the file without the password. An empty file named
  `reset-password` in `login/` makes the next start write a new password and sign out all sessions.
- Nothing leaves the NAS until the owner adds a notification channel. No telemetry, no update check, the browser
  loads nothing from outside (Content-Security-Policy `default-src 'self'`).

## x86_64 results

| Check | Result |
|---|---|
| Pull from Docker Hub, create, start | healthy after 15 s, `uid=1000 gid=1000` |
| First start | password file written, first scan found and watched Attic and It's MyTabs by catalog name |
| Sign-in | wrong password 401, right password 200, API without session 401, state-changing request without the app's request header 403 |
| Find apps (browser) | 6 ports found: Attic and It's MyTabs as App Center apps, ntfy, Mailpit and the test web server by page title, the SMTP port as port-only. 3 added with "Watch selected" |
| ntfy channel | test message delivered (ntfy JSON poll) |
| Email channel (SMTP, no encryption, Mailpit) | test message delivered |
| Outage | test web server stopped: marked down within 20 s (interval 20 s, 1 failure), "is down" sent to ntfy and email |
| Recovery | started again: marked up, "is back" with the outage length sent to ntfy and email, outage closed in the log |
| Channel errors | Telegram with a wrong token: the test shows Telegram's 401 message. A channel without its required field: 400 |
| Public status page | random link shows names and uptime only (no addresses), wrong link 404, works without sign-in |
| Restart | `down` / `up`: healthy after 8 s, all 5 checks and history kept. `kill` + `start`: answers at once |
| Password reset | `reset-password` file: new password written, marker removed |
| Read-only root / capabilities | writes outside the volumes fail, `CapEff 0000000000000000`, not privileged, bridge network |
| Memory / image | 22 MB in use, image 55.6 MB |
| Logs | no errors or tracebacks |
| Browser | no console errors besides the expected 401 before sign-in, no request to any outside host |

## aarch64 results (QEMU emulation)

| Check | Result |
|---|---|
| Pull (arm64 image), create, start | healthy after 15 s, `uname -m` aarch64, `uid=1000` |
| First start | scan found and watched Attic, It's MyTabs, ntfy and Mailpit |
| Sign-in | wrong password 401, right password 200 |
| Check now / ntfy test | Attic up (HTTP 200), test message delivered |

## Automated tests

`python tests/test_appglance.py` in the source repository: 18 unit and API tests (expected status codes, page
titles, catalog, password hashing, input validation, secret handling, HTTP/TCP checks, fingerprinting, and through
the real server: sign-in rules, a full down/alert/up flow with a webhook receiver, public page, export/import,
password change). All pass on `python:3.15.3-alpine3.25`.

## Notes

- Channels that need an outside account (DingTalk, Feishu, WeCom, ServerChan, PushPlus, Bark, Gotify, Discord,
  Slack) follow each service's documented webhook format (DingTalk and Feishu signing included) but were not sent
  to the real services during this test. ntfy, email, webhook and Telegram (error path) were tested.
- Times in notifications use UTC until a time zone is set in Settings (the browser always shows local time).
- The test web server, ntfy and Mailpit containers were only used for this test and are not part of the package.
