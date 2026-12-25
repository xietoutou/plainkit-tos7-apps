# DOStalgia 0.1.4 for TOS 7: test report

Package: `plainkit-dostalgia` (x86_64 only: upstream publishes an amd64 image only). Images, used unmodified and
pulled from Docker Hub: `droideparanoico/dostalgia:0.1.4` (the project's own image, DOStalgia: MIT) and
`nginxinc/nginx-unprivileged:1.31.7-alpine3.24` (the sign-in gate).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the images are pulled, the containers are created and started.
DOStalgia was used from a browser outside the Docker host's network, through the published port over plain HTTP.
Test games: no real games. Four tiny DOS programs (.COM files of about 100 bytes, written for this test) that draw
a VGA pattern and a title line, zipped as "Pixel Garden", "Night Grid", "Static Bloom" and "Twin Lights" (two
programs in one archive), plus an 80 MB archive for the upload test.

## Packaging notes

- Upstream has no sign-in at all: anyone who can reach its port can upload, change and delete games. Here the app
  container is not published. Only an nginx gate is (port 18245), and it asks for the username and password from
  `config/login.txt` (HTTP basic). The file is made on the first start (600, Username `admin` and a random
  password) and read again on each start. The password is kept only as a SHA-512 crypt hash in the gate's memory
  (`/tmp`, tmpfs), and it goes to `cryptpw` on stdin. The file is checked first (username letters, digits and
  `. _ - @`, password 8 to 64 characters, no spaces, Windows line ends are fine). A wrong file stops the gate with
  a message, and then nothing is published, so the app is never reachable without the sign-in.
- Both containers run as `1000:1000`, with all capabilities dropped, `no-new-privileges`, read-only root file
  systems and `/tmp` a tmpfs. The app gets `java.io.tmpdir` and Quarkus' upload folder in `data/.tmp`, which is
  emptied on each start, so uploads of up to 2 GB are not held in memory.
- IGDB keys, which upstream takes as environment variables, can be written into `config/igdb.txt` (a template is
  made, 600). They are checked (8 to 128 letters or digits) and exported only to the Java process, so they do not
  appear in `docker inspect`.
- Upstream bug worked around in the gate: the Edit page always sends `executable` with the other fields. When it
  does, the app patches the bundle, reloads the game from disk and drops the other fields, so title, year, genre,
  developer, publisher and description were never saved. A small njs script in the gate sends the executable on
  its own first (only if it changed), then the other fields. Other requests pass unchanged.
- The gate finds the app through Docker's DNS on each request, so a recreated app container is found again.
- Stopping: the shell stays process 1 and passes SIGTERM to Java ("dostalgia stopped"), exit 0.

## Results (x86_64)

| Test | Result |
|---|---|
| Fresh install: app healthy after about 10 s, gate after about 5 s, "sign-in set from config/login.txt". Both processes uid 1000, CapEff 0. Writing to `/app`, `/etc`, `/config` (app) and `/etc/nginx` (gate) fails. `login.txt` and `igdb.txt` 600 | PASS |
| Without the sign-in: `/` and `/api/games` 401, wrong password 401, the file's login 200. The internal `/plainkit-app/` path cannot be reached from outside (404). Only `/plainkit-health` answers without the sign-in (app status and version) | PASS |
| Upload of four test archives: main executable found, js-dos bundle made, the library lists the games. Play: js-dos starts, the program draws its VGA pattern and text (screenshot), `C:\>` after a key | PASS |
| Edit: title, year, genre, developer, publisher and description saved and shown in the library filters. Twin Lights: main executable changed to the other program together with the other fields in one Save, both kept, and the bundle's `[autoexec]` starts the new program | PASS |
| Delete through the gate removes the game. Saves: PUT, GET (same bytes) and DELETE of `/api/games/<id>/saves`. 80 MB upload in 5 s, app memory peak about 230 MB, nothing left in `data/.tmp` afterwards | PASS |
| `igdb.txt` with keys: "IGDB keys read from config/igdb.txt", `/api/igdb/status` configured. Bad keys: message and not used. Empty file: IGDB off, the app works without it | PASS |
| `login.txt` changed to a new username and a password with `$`, `'` and `"` (Windows line ends), gate restarted: old login 401, new 200. 5-character password, username with a space, missing username, username with `:`, password with a space: message in the log, port closed. Old file back: works | PASS |
| No password or hash in the logs or in `docker inspect` | PASS |
| Browser: the app's host, `fonts.googleapis.com` and `fonts.gstatic.com` (Press Start 2P font), and `v8.js-dos.com` on the Play page (js-dos and its WebAssembly emulator, as upstream's README says). Containers: no outside connections during a 130 s watch from a restart (no IGDB keys set) | PASS |
| `docker restart` 0.5 to 0.9 s. `docker stop` 0.4 to 1.3 s, exit 0 for both. SIGINT exit 0. Both killed, then started: healthy. Compose down and up: games kept. App container recreated with a new address while the gate kept running: all requests work | PASS |
| Memory: app about 90 MB idle and up to about 230 MB during an upload, gate about 3 MB. Images: about 230 MB and 60 MB | PASS |
