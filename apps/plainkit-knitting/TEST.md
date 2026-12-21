# Knitting Library 1.0.4 for TOS 7: test report

Package: `plainkit-knitting` (x86_64 only). Image, used unmodified and pulled from Docker Hub:
`zeetlex/knitting-library:1.0.4` (the project's own image, Knitting Library: MIT).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the image is pulled, the container is created and started. Knitting
Library was used from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.
The patterns, yarns and users in the tests and screenshots are made up: the pattern pages (charts and instructions)
were drawn by a script for the test, the yarn names ("Meadow Merino", "Harbour Cotton") are invented.

## Packaging notes

- One container, `1000:1000` (upstream's image starts as root to change file owners), all capabilities dropped,
  `no-new-privileges`, read-only root file system, `/tmp` is a tmpfs. The data is in `data/` (`/data`), the log
  files in `/tmp/logs` (shown in the container log and on the admin's Live Logs page).
- Sign-in: upstream shows a setup page to the first visitor, who creates the admin account. Until then anybody who
  can reach the app can claim it. Here the admin account is created on the first start, before the web server
  starts, from `login/login.txt` (644, a random password is written when the file is missing): `Username` and
  `Password` (12 to 64 characters, as upstream asks at least 12, bcrypt as upstream stores it). A marker in
  `data/.plainkit` makes later starts skip this, the password is then changed in the app.
- Forgotten password: upstream has a command line tool for it (`app.cli reset-password`). Here the login file uses
  the same code: user name and new password on the two lines and a line `Reset: yes`, then a restart. The password
  is replaced, that user's sessions are ended, the line becomes `Reset: done` (or `Reset: failed, ...` with the
  reason, the app starts anyway).
- Update check: upstream asks `api.github.com` for new releases every six hours (no setting to turn it off). At
  each start the app code (under 1 MB) is copied to `/tmp` and that address is replaced with one that goes nowhere,
  then the app is started from the copy with upstream's own start script. The start stops with a message if this
  ever does not apply to a later image. Nothing else is changed.

## Results (x86_64)

| Test | Result |
|---|---|
| Fresh install: `login/login.txt` written, admin created, healthy after 10 s. Processes (sh, uvicorn, tail) uid 1000, CapEff 0, NoNewPrivs 1. The copy uses the replaced release address | PASS |
| Before signing in: setup status says no setup needed, claiming the admin account through upstream's setup call is 409, recipes 401. Wrong password 401, the file's password signs in (also in the browser), admin rights | PASS |
| 8 patterns uploaded (4 as PDF with 1 to 3 pages, 4 as PNG pages), categories and tags, covers and pages made. Pattern viewer, two projects started (with a yarn), one finished, the round counter, 5 yarns with photos, inventory of yarn and tools, statistics. Two more users added: they see the library, admin pages are 403 for them | PASS |
| Password changed in the app (user sam): the new one works, the old one 401. File edited later without `Reset`: ignored, old password still works. Reset with the file: new password works, old password and the earlier session 401, `Reset: done`. Reset for an unknown user: message, `Reset: failed, User nobody was not found.`, the app starts. Password `short` in the file: message, the app does not start until the file is fixed | PASS |
| Browser: signed in, all pages (also Update Notes, Help and the Discover tab) contact only the app's host. No outgoing connections from the container during a 60 s watch | PASS |
| No passwords in the logs or in `docker inspect` | PASS |
| `docker restart`: healthy after 12.5 s. `docker stop` 5.4 s (exit 0). `docker kill` then start: 5.7 s. Compose down and up: 11.3 s, data and sign-in kept | PASS |
| Memory: about 55 MB. Image: about 163 MB download, 407 MB unpacked | PASS |

## aarch64: not offered

The project publishes an arm64 entry for 1.0.4, but its files are x86-64 programs: in the arm64 image
(`docker image inspect` reports arm64) the ELF header of `/bin/busybox` and of `/usr/local/bin/python3.12` gives
machine type 0x3e (x86-64), and under emulation `uname -m` prints x86_64. On an ARM NAS it would not start, so this
package is offered for x86_64 only. It can be added when the project publishes a working arm64 image.

## Notes for users

- AI text recognition (Settings > AI / Text recognition), reading yarn details from a shop link, and e-mail
  (Settings > Mail Server) are off until you set them up, they then contact the service or site you chose.
- Two-step sign-in can be turned on per user in Settings > My Account.
