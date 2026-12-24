# RyanSend 1.12.8 for TOS 7: test report

Package: `plainkit-ryansend` (x86_64 and aarch64). Image, used unmodified and pulled from Docker Hub:
`ryanlittlefield/ryansend:1.12.8` (the project's own image, RyanSend: MIT).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the image is pulled, the container is created and started.
RyanSend was used from a browser outside the Docker host's network, through the published ports over plain HTTP.
The shared files in the tests and screenshots are made-up samples (a 3 MB video, a zip file, a text file and a PDF).

## Packaging notes

- One container, `1000:1000`, all capabilities dropped, `no-new-privileges`, read-only root file system, `/tmp` a
  tmpfs. Upstream's image starts its entry script as root to change file owners, it is not used: the package runs
  `ryansend` directly. Two ports: 18242 the admin panel (the app's web page), 18241 the download links.
- `files/` is mounted read-only at `/files` and set as the admin panel's sharing root
  (`RYANSEND_ADMIN_SHARING_ROOT`), so only files there can be shared and the app cannot change them.
- First start: `ryansend init` makes `data/config.yaml` (600) with a random link signing key, the admin panel
  turned on and the Base URL `http://NAS-IP:18241` as a placeholder (Settings, then Restart Server, changes it).
  Its output contains a generated admin password and is discarded. The ko-fi donation image on the admin pages
  (`storage.ko-fi.com`) is turned off in this file (`remove_kofi: true`), the start stops with a message if a later
  version writes the file differently.
- Admin password: upstream sets it only with the interactive command `ryansend set-password`. Here it comes from
  `config/login.txt` (a random 26-character password is written when the file is missing). At each start the
  password is checked (15 to 64 characters, no spaces, quotes or backslashes, Windows line ends are fine), a wrong
  one stops the start with a message. When it differs from the last one applied (a SHA-256 in
  `data/.plainkit/applied`), it is passed to `set-password` through `script` (that command echoes it, the output
  is discarded) and the start checks that `config.yaml` changed.
- Stopping: `ryansend` has no handler for SIGTERM, as process 1 it would ignore it and be killed after 10 s. The
  shell stays process 1, stops `ryansend` and exits with 0.

## Results (x86_64)

| Test | Result |
|---|---|
| Fresh install: healthy after 9 s, "admin password set from config/login.txt" in the log. Process uid 1000, CapEff 0, NoNewPrivs 1. Writing to `/etc` and `/files` fails (read-only). `config.yaml` 600 with the placeholder Base URL, admin panel on, sharing root `/files`, `remove_kofi: true` | PASS |
| Admin panel: `/` 303 to the login page, `/admin/files` without a session 401. Wrong password "Invalid password", the file's password goes to the file list. Download port without a token 404 | PASS |
| Share link for the 3 MB video: downloads the same bytes, again 200, a range request 206. A token with one changed character 404. Single-use link: first 200, second 404. Paths with `../` out of `files/` are refused | PASS |
| Base URL set to `http://192.168.1.10:18241` in Settings (Save Configuration): saved, new links use it after Restart Server (the app reloads itself, the container keeps running) | PASS |
| New password written into `login.txt` (Windows line ends), restart: "admin password set" in the log, old password 401, new one works. Next restarts with the same file: not set again. 6-character password and a password with spaces: message in the log, the app does not start. Back to a good password: starts | PASS |
| Upstream behaviour, noted in the description: a used single-use link (not yet expired) works once more after a restart, the list of used links is kept in memory only | NOTE |
| No admin password, no signing key and no download token in the logs or in `docker inspect` (the log lists each download with the file path, the note and a short token id) | PASS |
| Browser on the admin pages (files, folders, share, Settings): only the app's host, no ko-fi image. Container: no connections to other hosts during a 130 s watch with a restart (the certificate renewal task does nothing while Let's Encrypt is off) | PASS |
| `docker restart` 0.8 s. `docker stop` 0.5 s (exit 0), also SIGINT (exit 0). `docker kill` then start: healthy. Compose down and up: config and the changed password kept | PASS |
| Memory: about 2 MB idle. Image: about 150 MB unpacked | PASS |

## Results (aarch64)

The arm64 image of the same tag, run under QEMU (`uname -m` aarch64): `config.yaml` made with `remove_kofi: true`,
the admin password set from login.txt, healthy after 6 s, the file's password signs in, uid 1000 with CapEff 0,
`docker stop` 0.6 s (exit 0).
