# Shimmie2 2.12 for TOS 7: test report

Package: `plainkit-shimmie2` (x86_64 and aarch64: `shish2k/shimmie2:2.12`, the official image of the Shimmie2 project
on Docker Hub for amd64 and arm64, Shimmie 2.12.15 inside). The image is used unmodified (Shimmie2: GPL-2.0-or-later).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directories are owned by 1000:1000, then the image is pulled, created and started. Shimmie2 was used from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- One service, `user: 1000:1000`, read-only root file system, `/tmp` as tmpfs, all capabilities dropped,
  `no-new-privileges`, SQLite database. Port 8080 inside, published as 18161.
- The image starts supervisord as root (it runs `useradd` and writes its nginx and php-fpm configs to `/etc`). The
  package replaces this with a start script that writes the same nginx rules as upstream's `.docker/run.php` to
  `/tmp`, runs php-fpm and nginx as uid 1000 (socket, pid files and configs in `/tmp`) and restarts the container
  if either stops (`wait -n`). Upload buffers of nginx and PHP are in `data/tmp` on the disk, not in memory.
- nginx: `/data/` is not served as files, except the generated CSS and JS bundles in `data/cache/style`,
  `data/cache/script` and `data/cache/initscript` that the pages load. Pictures and thumbnails are served from the
  warehouse paths `/_images/` and `/_thumbs/` exactly as upstream does.
- First start: Shimmie's own CLI installer (`INSTALL_DSN=sqlite:data/shimmie.sqlite php index.php`).
- Administrator: Shimmie gives administrator rights to the first account that signs up, so whoever opens the site
  first would own it. The package writes `login/admin-password.txt` (user `admin`, random password, readable with
  File Manager), creates that user as administrator directly in the database (bcrypt, as Shimmie does) and turns
  sign-ups off (`login_signup_enabled false`). The administrator can create accounts under Board Admin > Create
  User or turn sign-ups on in Board Config.
- Reset: when the User or Password line of the file changes (a SHA-256 of both is kept in `data/.plainkit-login`),
  the next start sets that password and the admin class for that user, or creates it. Shimmie's session cookie
  depends on the password hash, so this also ends that user's sessions. The file is checked first (user name
  with letters, digits, `-` and `_` up to 32 characters as Shimmie requires, password at least 12 characters and
  different from the user name), otherwise the container stops with a clear `PlainKit:` message.
- Shimmie's upload limit is 1 MB per file and 3 files by default, too small for photos: the first start sets
  100 MB per file and 20 files (`upload_size`, `upload_count`), matching the PHP limits of the package. It also
  turns on the video extension (`handle_video`, ffmpeg is in the image). `php index.php db-upgrade` runs on every
  start.
- Anonymous visitors can browse posts (Shimmie has no members-only mode), but cannot upload, comment or change
  anything. This is said in the app description.

## Results

| Test | Result |
|---|---|
| Fresh install: healthy after 10 s, uid 1000 for bash, nginx and php-fpm, CapEff/CapBnd 0, NoNewPrivs 1, read-only root, no anonymous volumes | PASS |
| Login file created (user `admin`, random password, mode 644), installer and administrator creation logged | PASS |
| Wrong password: "Can't find anybody with that username and password", right password: logged in, cookies `shm_user` and `shm_session` | PASS |
| Sign-ups off: `/user_admin/create` shows "Signups Disabled" | PASS |
| Anonymous: post list and post pages 200, `/upload` and `/setup` 403 | PASS |
| `/data/shimmie.sqlite`, `/data/config/shimmie.conf.php`, `/data/cache/event_listeners/`, `/data/images/`, `/.docker/run.php`: 404 | PASS |
| CSS bundle in `/data/cache/style/` served (200 text/css), pages styled | PASS |
| Upload of 6 JPEG/PNG images in two batches with common tags, thumbnails created (ImageMagick), image and thumbnail URLs 200 with the right type | PASS |
| Upload of an MP4 video: post with video player and a thumbnail (ffmpeg) | PASS |
| Upload of a 6.5 MB PNG (over Shimmie's default 1 MB limit) | PASS |
| Upload buffers in `data/tmp` are removed after the uploads | PASS |
| Tag search `garden`: 3 posts | PASS |
| Board Admin > Create User: new user can log in and upload, gets 403 on Board Config | PASS |
| Restart with the file unchanged: saved session still logged in | PASS |
| New password for `admin` in the file + restart: old session logged out, old password refused, new password works | PASS |
| New user `boss` in the file (CRLF line endings) + restart: created as administrator, can log in | PASS |
| Password too short / user name with a space: container stops with a `PlainKit:` message until the file is fixed | PASS |
| Uninstall and reinstall with data kept: posts, accounts and login kept | PASS |
| Memory: about 35 MB idle | PASS |

## Notes for users

- Anyone who can reach the NAS can browse the posts. Keep private pictures off the board or use the Private Post
  extension.
- A password changed in the web UI is not written back to `login/admin-password.txt`.
- Upload limits can be lowered in Board Config. Raising Shimmie's limit above 100 MB per file has no effect, because
  PHP in this package accepts at most 100 MB per file.
