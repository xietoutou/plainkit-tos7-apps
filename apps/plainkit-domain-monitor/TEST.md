# Domain Admin 1.6.80 for TOS 7: test report

Package: `plainkit-domain-monitor` (x86_64 and aarch64). Image, used unmodified and pulled from Docker Hub for amd64
and arm64:

- `mouday/domain-admin:v1.6.80`: the Docker image of Domain Admin (MIT), published by the author of the project
  (mouday, Peng Shiyu) for https://github.com/dromara/domain-admin. It contains the Flask application with
  gunicorn on Python 3.7 (Alpine). The default database is SQLite, so no database container is needed.

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the image is pulled, created and started. The app was used from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. The sample data in the
screenshots (a group, example.com, example.org and wikipedia.org as certificates and domains, two web monitors)
was added for this test.

## Packaging notes

- One container, `plainkit-domain-monitor`. Port 18192 to 8000, where gunicorn serves the API and the web pages.
- It runs as `1000:1000` with all capabilities dropped, `no-new-privileges` and a read-only root file system.
  `/tmp` and `/app/temp` (exports, uploads for imports) are tmpfs. The image runs as root by default, nothing in
  the app needs it. `TZ=UTC`, `APP_MODE=production`.
- Data: `database/` (SQLite database, ACME account, cache), `logs/`, `login/`.
- `SECRET_KEY`: without it, upstream picks a random key at every start, so a restart signed everybody out. The
  start command creates one in `database/.plainkit/secret-key` (mode 600) and passes it in.
- Sign-in: upstream creates the administrator `admin` with the password `123456`. The start command:
  - writes `login/admin-password.txt` (User `admin` and a random password) when the file is missing;
  - checks the file (User: letters, digits, dot, dash, underscore, @, Password: at least 10 characters,
    otherwise the container stops with a message);
  - when the file is new or changed (a SHA-256 of user and password is kept in `database/.plainkit/applied`), it
    initialises the database with the upstream code and sets user name and password of the first administrator
    with the upstream user model and its bcrypt function, checks the result and only then starts gunicorn. A user
    name that belongs to another account is refused with a message.
  A password changed in the app stays until the file is changed, a changed or deleted file resets it.
- Self-registration stays off (upstream default). `ALLOW_COMMANDS` is not set, so the reload commands after a
  certificate deployment over SSH are limited to the upstream whitelist (nginx and OpenResty reloads).
- Health check: `/api/getSystemVersion` on 8000.

## Results (x86_64)

- Fresh install: healthy after 10 s (pull excluded). The log shows the PlainKit lines about the new password file
  and the applied password. The package's compose file and the tested one are identical (paths aside).
- `/` answers 200, `/api/getSystemVersion` answers without sign-in (upstream whitelist). The file password signs
  in, `admin` / `123456` and a wrong password are refused, registration is refused, API calls without a token are
  refused.
- In the browser at the LAN address: sign-in page, dashboard, certificate list, domain list and web monitors work
  in English (`Language` menu), a few labels stay in Chinese. A wrong password shows the upstream error message.
  The only request to another site is two badges from img.shields.io.
- Restart: stop about 0.7 s (exit 0), healthy again after about 8 s, no PlainKit line. A token from before the
  restart is still valid, so the kept secret key works.
- Own password and another user name (`ops`) written into the file: applied at the next start, the new
  credentials work, the old ones are refused.
- Password changed in the app (upstream change-password API): the new password works, after a restart with the
  file unchanged it still works (no PlainKit line) and the file password is refused. A new password written into
  the file afterwards replaces it at the next start, the app password is then refused. The domains are kept.
- Invalid file (a 5-character password, a user name with a space): the container stops with
  "PlainKit: login/admin-password.txt needs a Password line (at least 10 characters)" or "... needs a User line
  (letters, digits, dot, dash, underscore, @)" and starts again once the file is fixed.
- Password reset: after deleting the file and restarting, a new random password for `admin` is written and works,
  the previous credentials are refused.
- Container recreated (down and up): password and data kept, no PlainKit line.
- Logs: no password in the container log or in `logs/`.
- Processes run as uid 1000 (gunicorn master and worker).
- Sample data: certificate checks of example.com, example.org and www.wikipedia.org, WHOIS dates of the three
  domains and the two web monitors work from the container.
- Memory: about 106 MB.

## Results (aarch64, QEMU)

- Image `mouday/domain-admin:v1.6.80` (linux/arm64), run under QEMU user emulation on x86_64.
- Fresh install: healthy after 25 s under emulation, with the same three PlainKit lines as on x86_64 (new password
  file, applying, applied).
- `/` answers 200, `/api/getSystemVersion` answers 1.6.80 with registration off. The file password signs in,
  `admin` / `123456` and a wrong password are refused, API calls without a token are refused.
- Processes run as uid 1000 (gunicorn master and worker). `uname -m` in the container: aarch64.
- Restart: healthy again after 12 s under emulation, no PlainKit line, the password still works.
- Memory: about 165 MB under emulation.

## Screenshots

1. `01-sign-in.png`: sign-in page.
2. `02-dashboard.png`: dashboard with the counts of certificates, domains and web monitors.
3. `03-cert-monitor.png`: certificate list with the days left.
4. `04-domain-monitor.png`: domain list with the WHOIS expiry dates.
5. `05-web-monitor.png`: web monitors.
