# easyReader 1.11.6 for TOS 7: test report

Package: `plainkit-easyreader` (x86_64 and aarch64). Image, used unmodified and pulled from Docker Hub:
`dls7788/easy-reader:1.11.6` (the project's own image, easyReader: MIT).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the image is pulled, the container is created and started. easyReader
was used from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. The books
in the tests and screenshots are made up: five short novels (three TXT, two EPUB) written by a script for the test,
with invented titles, authors and text.

## Packaging notes

- One container, `1000:1000`, all capabilities dropped, `no-new-privileges`, read-only root file system, `/tmp` is
  a tmpfs. The books are in `books/` (`/app/books`), the database and everything else the app writes in `data/`
  (`/app/data`).
- Sign-in: upstream creates the account `admin` / `admin123` on the first start and asks for a new password at the
  first sign-in, so whoever signs in first sets the password. Here, before the app starts, the app's own database
  code makes the tables and that account, then it gets the user name and password from `login/login.txt` (644, a
  random password is written when the file is missing): `Username` (3 to 32 letters, digits, `_` or `-`) and
  `Password` (12 to 64 characters with upper and lower case letters, a digit and a sign, as upstream asks for
  strong passwords), stored as a bcrypt hash like upstream does. `admin123` never works. A marker in
  `data/.plainkit` makes later starts skip this, the password is then changed in the app. Registration needs an
  invite code from an admin (upstream's default).
- Forgotten password: user name and new password on the two lines and a line `Reset: yes`, then a restart. The
  password is replaced, that user's tokens are ended (upstream's token version), the line becomes `Reset: done` (or
  `Reset: failed, no user ...`, the app starts anyway).
- Update check and anonymous usage statistics: both contact the project's site `easyreader.ucool.uk`. They are
  turned off with upstream's own switches `UPDATE_CHECK=off` and `USAGE_STATS=off`.
- Web fonts: the page asks `fonts.googleapis.com` for Noto Sans SC and Noto Serif SC (in `index.html` and in the
  CSS). At each start the server code and the web page (about 11 MB) are copied to `/tmp` and these lines are
  removed, the other files are linked. The browser then uses its own Chinese fonts. The start stops with a message
  if this does not apply to a later image.
- Stop: node runs as process 1 and ignored the stop signal (10 s, then killed). A small file loaded before the app
  makes it exit at once on the stop signal (the database is SQLite in WAL mode).

## Results (x86_64)

| Test | Result |
|---|---|
| Fresh install: `login/login.txt` written, admin made from it, healthy after 10 s. The app process (node) uid 1000, CapEff 0, NoNewPrivs 1 | PASS |
| Before signing in: library, shelf, history, settings, users, OPDS sources and the OPDS catalog 401. `admin` / `admin123` 401, wrong password 401, the file's password signs in (also in the browser), no forced password change, admin rights | PASS |
| Registration without invite code refused. Invite code made by the admin: a user registers with it, the same code cannot be used again. That user reads the library, settings, users and scanning are 403 | PASS |
| 5 books put into `books/`, scan in the browser, the scan batch reviewed and applied: 5 books in the library. Book page, reader with contents (12 chapters from a TXT file), EPUB reader, night mode, authors edited | PASS |
| Password changed in the app: the new one works. File edited later without `Reset`: ignored, old password still works. Reset with the file: new password works, old password and the earlier token 401, `Reset: done`, the other user is kept. Reset for an unknown user: `Reset: failed, no user nobody`, the app starts. Password without upper case letters in the file on a first start: message, no database written, the app does not start until the file is fixed | PASS |
| Browser: library, book page, reader, shelf, history, external OPDS sources, settings and the OPDS page contact only the app's host (no web fonts). No outgoing connections from the container during a 60 s watch | PASS |
| No passwords in the logs or in `docker inspect` | PASS |
| `docker restart`: healthy after 6.4 s. `docker stop` 0.6 s (exit 0). `docker kill` then start: 5.8 s. Compose down and up: 7.4 s, books, data and sign-in kept | PASS |
| Memory: about 110 MB with 5 books. Image: about 131 MB download, 402 MB unpacked | PASS |

## Results (aarch64)

The arm64 image of the same tag, pulled by its digest and run under QEMU (`uname -m` aarch64, the node program's
ELF machine type 0xb7, aarch64): healthy after 14 s, admin made from the login file, `admin123` 401, anonymous
library 401, the scan put the 5 books into the library (the SQLite module is native code), reset with the file
works and ends the old token, `docker stop` 0.6 s (exit 0).

## Notes for users

- The user interface is in Chinese.
- AI helpers (DeepSeek, MiniMax, Ollama and others), invite e-mails (SMTP) and external OPDS catalogs contact the
  service you set up, only after an admin sets them up. Read aloud uses the browser's own voice unless MiniMax is
  set up.
- Book covers (images only) can be opened without signing in by whoever knows their address, as upstream serves
  them.
- HTTPS with your own certificate can be turned on in the settings (port 3443 inside the container), it is not
  published by this package.
