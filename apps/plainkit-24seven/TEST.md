# 24seven 0.5.7 for TOS 7: test report

Package: `plainkit-24seven` (x86_64 only: upstream publishes an amd64 image only). Image, used unmodified and
pulled from Docker Hub: `richy1989/24seven:0.5.7` (the project's own image, 24seven: MIT).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the image is pulled, the container is created and started.
24seven was used from a browser outside the Docker host's network, through the published port over plain HTTP.
Test data: an `.ics` file with ten appointments (one a weekly recurring meeting) and eight tasks, a second `.ics`
file, and a `.vcf` file with four contacts, all written by a script for this test.

## Packaging notes

- Upstream lets anyone who opens a new install register, and the first account to do so becomes the server's
  admin. Here the first start listens on 127.0.0.1 only, registers the first account from `config/login.txt`
  through upstream's own register API, stops the app, and only then opens the port. The file is made on the first
  start (600, Email `admin@calendar.local` and a random password that meets upstream's password rules). It is
  checked first (an e-mail address with a domain, password 8 to 128 characters with upper and lower case, a
  digit and a symbol, no spaces, quotes or backslashes, Windows line ends and trailing spaces are fine). A wrong
  file or a failed registration stops the start with a message and the port stays closed. After that the account
  lives in 24seven and `login.txt` is not read again. Later sign-ups wait until the admin activates them
  (upstream's behaviour).
- The JWT signing key, which upstream requires as an environment variable, is generated once into
  `data/jwt-signing.key` (600) and passed to the app at each start.
- `config/address.txt` (template made, 600) can set the address used in password reset and activation links: it
  is checked and passed as `PUBLIC_BASE_URL`. Without it the links are relative.
- The image also contains nginx, which is not used: the app serves the web page and the API itself on one port
  (`ASPNETCORE_WEBROOT` points at the bundled web files). `FORWARDED_TRUSTED_NETWORKS=127.0.0.1/32`, so clients on
  the LAN cannot set their own address with forwarded headers.
- The container runs as `1000:1000`, with all capabilities dropped, `no-new-privileges`, a read-only root file
  system and `/tmp` a tmpfs. The app is process 1 after the first-start step and handles SIGTERM itself.

## Results (x86_64)

| Test | Result |
|---|---|
| Fresh install: healthy after about 10 s, "first account admin@calendar.local created, it is the admin". Process uid 1000, CapEff 0, process 1 is the app. Writing to `/app`, `/etc`, `/usr` and the web files fails. `login.txt`, `address.txt`, `jwt-signing.key`, `calendarit.db` and the data protection keys 600 | PASS |
| Sign-in in the browser with the file's login. Month, week, day and list views, task panel, contacts. Wrong password 401 | PASS |
| Import of the two `.ics` files (18 items) and the `.vcf` file (4 contacts): the recurring meeting is expanded over the following weeks, tasks shown in the task panel, contacts listed with their companies. New appointment with a location made in the browser: saved and shown after a reload | PASS |
| Second user signs up: 202, sign-in refused as not activated. The admin activates the account in Settings, Users: sign-in 200 | PASS |
| CalDAV and CardDAV on `/dav/`: `/.well-known/caldav` redirects there, without login 401, wrong password 401. PROPFIND lists the Personal and Work calendars and the address book, REPORT returns the appointments, PUT of a new event 201 and an update 204, GET returns it | PASS |
| Password reset link: without `address.txt` relative (`/reset-password?...`). With `Address: http://<test host address>:18247` and a restart: "public address ... from config/address.txt" and the link uses it. Bad address: message and not used | PASS |
| Password changed in 24seven, restarted: old password 401, new 200. `login.txt` edited afterwards: ignored, the account keeps its password | PASS |
| Fresh installs with a bad `login.txt` (e-mail `admin`, `admin@calendar`, password too short, without upper case, without a symbol, with a space, with `"`): message in the log, port closed, no account made. E-mail `Pete.R+cal@home.lan` with password `Fine$%&-Pass9`, and a file with Windows line ends and trailing spaces: account created, sign-in 200 | PASS |
| No password or key in the logs or in `docker inspect` | PASS |
| Browser: only the app's host. Container: no outside connections during a 130 s watch from a restart, no update check or telemetry in the code | PASS |
| `docker stop` 0.55 s, exit 0. SIGINT exit 0. Killed, then started: healthy after about 6 s. Compose down and up: calendars, tasks, contacts and accounts kept | PASS |
| Memory: about 92 MB idle. Image: about 300 MB | PASS |
