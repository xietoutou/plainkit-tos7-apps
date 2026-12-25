# Trident Studio 0.9.0 for TOS 7: test report

Package: `plainkit-trident` (x86_64 only: upstream publishes an amd64 image only). Image, used unmodified and
pulled from Docker Hub: `mugenoesis/trident:0.9.0` (the project's own image, Trident: AGPL-3.0, with the
OrcaSlicer engine: AGPL-3.0).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the image is pulled, the container is created and started.
Trident was used from a browser outside the Docker host's network, through the published port over plain HTTP.
Test models: the samples that come with Trident (3DBenchy, Calibration Cube) and a revolved vase STL written by a
script for this test.

## Packaging notes

- Upstream starts with no login at all: until the first visitor picks single-user or multi-user mode, anyone who
  can reach the port uses it, and single-user mode never asks for a password. Here, before the server starts, the
  first start creates the account from `config/login.txt` and turns on multi-user mode, with upstream's own
  account store and password hashing (PBKDF2). The file is made on the first start only when there is no account
  database yet (600, Username `admin` and a random password). It is checked first (user name 3 to 64 letters,
  digits, `.`, `-` or `_`, password 8 to 128 characters without spaces, Windows line ends and trailing spaces are
  fine). A wrong file stops the start with a message.
- Upstream has no way to change a password. So at each start the password from `login.txt` is set again on that
  account when it differs (log line "password of admin set from config/login.txt"): to change it, edit the file
  and restart. If the account no longer exists, or the instance was switched to single-user mode in Trident, the
  file is not used and the log says so. If the file is deleted, the accounts are left as they are.
- The image's program files (`/opt/api`, `/opt/orcaslicer`, `/entrypoint.sh`, about 22,000 files) are readable by
  owner and group root only. The container runs as `1000:1000` with the supplementary group 0 so it can read
  them. That group gives no privileges: all capabilities are dropped, `no-new-privileges`, the root file system is
  read-only, and nothing on the volumes belongs to group 0.
- The slicer writes its log (`00000.log`) to the current folder and aborts when it cannot (the job then fails with
  "boost::filesystem::create_directories: Invalid argument"). The app therefore runs from `/tmp` (a tmpfs), with
  `HOME`, `XDG_CACHE_HOME` and `XDG_CONFIG_HOME` there too.
- `ORCA_API_EXPERIMENTAL_BAMBU_CLOUD=false`: the experimental Bambu cloud sign-in stays off (it is off by default
  upstream too). Sending to Bambu printers in LAN mode, Moonraker and OctoPrint is unchanged.
- The image's own entrypoint starts Xvfb (for thumbnails) and then the API (uvicorn). It stops cleanly on SIGTERM.

## Results (x86_64)

| Test | Result |
|---|---|
| Fresh install: healthy after about 10 s, "account admin created from config/login.txt, sign-in is required (multi-user mode)". Process uid 1000, CapEff 0. Writing to `/opt/api`, `/opt/orcaslicer`, `/etc` and `/usr` fails. `login.txt`, the databases and models 600 | PASS |
| `/auth/status` shows multi-user mode. Sign-in in the browser with the file's login, wrong password 401. Upload, jobs and printers without a session 401 | PASS |
| Browser: STL upload with 3D preview, vendor, printer, filament and process chosen (Creality Ender-3 V3 SE), sliced: 301 layers, 22 g, layer preview, G-code download. 3DBenchy sample sliced through the API: G-code of 3.6 MB, `;TIME:2634` | PASS |
| Resin: Calibration Cube sliced for an Elegoo Mars with an Elegoo resin: `.ctb` file, 184 layers, 21.6 ml | PASS |
| Profiles: 1194 FDM printers of 71 vendors, 162 resin printers of 21 vendors, the five sample models listed | PASS |
| Second account added in the cog menu: signs in, the same name again 409, adding without a session 401 | PASS |
| Password changed in `login.txt`, restarted: old password 401, new 200. Restarted again unchanged: no change made. Password `a"b\c'd$e!x9` in a file with Windows line ends: sign-in 200 | PASS |
| Bad `login.txt` (user name `ab`, `a b c`, `ad/min`, password of 7 characters, password with spaces): message in the log, the app does not start. Unknown user name: "there is no account nobody, config/login.txt not used". File deleted: "config/login.txt is missing, accounts left as they are" | PASS |
| Switched to single-user in Trident: next start says the file is not used. Switched back to multi-user: next start makes no change | PASS |
| No password in the logs or in `docker inspect` | PASS |
| Browser: only the app's host (the API page `/docs` loads its viewer from cdn.jsdelivr.net). Container: no outside connections during a 130 s watch from a restart | PASS |
| `docker stop` about 1 s, exit 0. SIGINT exit 0. Killed, then started: healthy after about 6 s. Compose down and up: models, jobs and accounts kept | PASS |
| Phone sized window (390 x 844): the layout stacks and works | PASS |
| Memory: about 260 MB idle, about 400 MB while slicing the sample. Image: about 1.7 GB | PASS |
