# dmOffice 2.3.2 for TOS 7: test report

Package: `plainkit-dmoffice` (x86_64 only: upstream publishes an amd64 image only). Image, used unmodified and
pulled from Docker Hub: `taloan/dmoffice:2.3.2` (the project's own image, dmOffice: AGPL-3.0).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the image is pulled, the container is created and started.
dmOffice was used from a browser outside the Docker host's network, through the published port over plain HTTP.
Mail was tested against a throwaway GreenMail server (IMAPS and SMTPS with a self-signed certificate) on the app's
Docker network, removed after the test. All mails, events, contacts and files were written by scripts for this
test, with `example.test` addresses.

## Packaging notes

- Upstream's first visitor creates the admin account, with a one-time code that upstream prints in the log. Here
  the first start runs dmOffice on 127.0.0.1 only with a random setup code (`DMOFFICE_SETUP_CODE`), creates the
  admin account from `config/login.txt` through upstream's own `/api/auth/setup`, stops it, and only then starts
  dmOffice on the published port. The file is made on the first start (600, Username `admin` and a random
  password). It is checked first (user name 2 to 40 lower case letters, digits, `.`, `-` or `_`, starting with a
  letter or digit, no `..`, password 8 to 128 characters without spaces, Windows line ends and trailing spaces are
  fine). A wrong file or a failed setup stops the start with a message and the port stays closed. After that the
  account lives in dmOffice (password change in Settings) and the file is not read again.
- Upstream requires a master key (`DMOFFICE_MASTER_KEY`) for a new install and wants it kept outside the data
  folder. It is generated on the first start into `config/master-key.txt` (600, 64 hex characters) and passed to
  dmOffice at each start. If the file is missing while data exists, or its key line is broken, the start stops
  with a message instead of running without it. The key is not written anywhere under `data/`.
- The image's start script hands `/data` to uid 1654 when it runs as root. The container runs as `1000:1000`
  instead (the script's non-root path, same command), with all capabilities dropped, `no-new-privileges`, a
  read-only root file system and `/tmp` a tmpfs. `TZ=UTC` (the image sets Europe/Berlin): the time zone of each
  account is a dmOffice setting, and dmOffice offers to take the browser's time zone at the first sign-in.
- `DMOFFICE_TRUSTED_PROXIES` is empty, so clients on the LAN cannot set their own address with forwarded headers.

## Results (x86_64)

| Test | Result |
|---|---|
| Fresh install: healthy after about 15 s, "first account admin created from config/login.txt, it is the admin". Process uid 1000, CapEff 0, process 1 is `dotnet /app/DmOffice.Server.dll`. Writing to `/app`, `/etc`, `/usr` and `/opt/photo-engine` fails. `login.txt`, `master-key.txt` and all data files 600 | PASS |
| `/api/auth/state` says no setup is needed, `/api/auth/setup` answers 409. Sign-in in the browser with the file's login, wrong password 401, admin API without a session 401 | PASS |
| Mail: account added (IMAPS and SMTPS, with "accept any certificate" for the self-signed test server), test 200 for IMAP and SMTP. Four mails delivered to the test mailbox appear in the inbox, one newsletter sorted into "Other". A mail written and sent in the browser arrives in the other test mailbox (checked over IMAP) | PASS |
| CalDAV, CardDAV, WebDAV on `/dav/` with an app password: without login 401, wrong password 401. Calendars and address book listed, PUT of events (one weekly) and a task 201, REPORT returns them. Contacts PUT 201. Files PUT 201, GET returns the content, MKCOL 201. `/.well-known/caldav` redirects to `/dav/`. The browser shows the events in the week view, the contacts and the files | PASS |
| Second account added in Admin, Users: signs in, not an admin, admin API 403. The same name again refused | PASS |
| Password changed in dmOffice: old 401, new 200, other sessions signed out. Restarted, killed, compose down and up: the new password still works, `login.txt` not used again | PASS |
| Fresh installs with a bad `login.txt` (user name `Admin`, `a`, `.admin`, `ad..min`, `ad min`, password of 7 characters, password with spaces): message in the log, port closed, no account made. User name `pete.r-2_x` with password `a"b\c'd$e!x9` in a file with Windows line ends and trailing spaces: account created, sign-in 200 | PASS |
| `master-key.txt` moved away while data exists, or with the key line replaced by `Key: short`: message in the log, dmOffice does not start | PASS |
| No password or master key in the logs, in `docker inspect` or in any file under `data/` | PASS |
| Browser: only the app's host. Container: no outside connections during a 130 s watch from a restart, nor while the overview, headlines, chat and journal were opened (weather, news, place names and the other online helpers start only when they are set up) | PASS |
| `docker stop` about 0.6 s, exit 0. SIGINT exit 0. Killed, then started: healthy after about 8 s | PASS |
| Phone sized window (390 x 844): mail list with the bottom bar | PASS |
| Memory: about 160 MB in use. Image: about 810 MB | PASS |
