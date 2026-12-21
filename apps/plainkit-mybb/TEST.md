# MyBB 1.8.41 for TOS 7: test report

Package: `plainkit-mybb` (x86_64 only). Images, used unmodified and pulled from Docker Hub:
`mybb/mybb:1.8.41` (the project's own image, published for amd64 only, MyBB: LGPL-3.0), `mysql:8.4.13`,
`nginxinc/nginx-unprivileged:1.31.7-alpine3.24` and `alpine:3.25.0`.

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the images are pulled, the containers are created and started. MyBB was
used from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. All names, posts
and addresses in the tests and screenshots were made up for this test.

## Packaging notes

- Five containers, all `1000:1000`, all capabilities dropped, `no-new-privileges`; all but MySQL with a read-only root
  file system and `/tmp` on tmpfs:
  - `plainkit-mybb-secrets` (alpine) creates the database passwords, then idles.
  - `plainkit-mybb-db`: MySQL 8.4, binary log and performance schema off.
  - `plainkit-mybb-init` (MyBB image) copies MyBB into `html/` on the first start (upstream's entrypoint does this as
    root), runs upstream's install wizard once, puts the board-address plugin in place, applies the login file, then
    idles.
  - `plainkit-mybb`: PHP-FPM on port 9000 inside the app network only. PHP errors go to the log, not into pages.
  - `plainkit-mybb-web` (nginx) on 18222, the only published port: files from `html/` read-only, PHP to the FPM
    container. `inc/`, `install/`, `admin/backups/`, `admin/inc/`, `admin/modules/`, `cache/` (except theme style
    sheets) and hidden files answer 404, and so does PHP in `uploads/`, `cache/`, `images/` and `jscripts/`.
- Install: upstream's wizard (`install/index.php`) is driven step by step with curl against PHP's own web server on
  127.0.0.1 inside the helper: MySQL (utf8mb4), board name Forums, administrator from `login/admin-password.txt`
  (644, Username `admin`, random password). Each step's answer is checked. A marker in `secrets/` is written only
  after the last step, so an interrupted install runs again at the next start. The wizard's `install/lock` stays.
- Board URL: MyBB writes its Board URL setting into every link and asset address. A NAS has no fixed name, so the
  small plugin `inc/plugins/plainkit_lanurl.php` (written and turned on by the helper at every start) sets the Board
  URL and the asset address to the Host the board was opened with (checked against a host name or IP pattern).
- Registration type is set to "admin" (administrator activation), because the app sends no e-mail and upstream's
  default (e-mail verification) would leave new members stuck. Everything else is upstream's default.
- Login file: when it changes, the helper uses MyBB's own UserDataHandler to set the password (with MyBB's own rules)
  or create the account, puts it in the Administrators group and deletes its sessions and admin sessions.
- The MyBB image stops with SIGQUIT (php-fpm's graceful stop), so the helper traps QUIT too.

## Results (x86_64)

| Test | Result |
|---|---|
| Fresh install: all five containers healthy, install wizard done in about 10 s, uid 1000, CapEff 0, NoNewPrivs 1. `inc/config.php` (database password) and the files in `secrets/` are owner-only | PASS |
| Sign-in with the login file works on the board and in the Admin CP, a wrong password is refused | PASS |
| Anonymous: Admin CP shows only its sign-in form, User CP asks to sign in. Private folders and `inc/config.php` answer 404 | PASS |
| Links and assets follow the address used (LAN IP or another host name), the browser contacts only the board's host on every page tried, the Admin CP included | PASS |
| Forums, threads and replies created, a new thread with an attachment posted from the web form: the attachment is downloadable by members | PASS |
| Registration type is "admin" in the settings | PASS |
| Restart of the whole app: healthy again after about 6 s, sign-in kept, no second install | PASS |
| Password changed in the file, restart: the new password works, the old one is refused and the session from before is signed out | PASS |
| A different name in the file: that administrator is created and can open the Admin CP, the first one stays and keeps its session | PASS |
| Restart without a change to the file: sessions kept, nothing applied again | PASS |
| Invalid login file (password too short, password containing the name, name too short): the helper stops with the message, the board keeps running with the last accounts. With the file fixed it is healthy again | PASS |
| Login file deleted: a new one with a new random password is written and applied, the old password is refused | PASS |
| No password in the container logs | PASS |
| `docker kill` then start: PHP answering after 0.6 s, MySQL after 1 s. Compose down and up: answering again, threads and accounts there. `docker stop` 0.7 s (web), 0.5 s (PHP), 0.4 s (helper), 1.6 s (MySQL), 0.5 s (secrets), all exit 0 | PASS |
| Connections: MyBB's own Version Check task asked mybb.com and the MyBB blog feed once after install (weekly after that, upstream default, can be turned off in the Task Manager). During a 60 s watch while browsing, no other connection | PASS |
| Memory: MySQL about 205 MB, PHP about 19 MB, nginx about 3 MB, helpers under 1 MB. Images: MyBB 113 MB, MySQL 803 MB, nginx 61 MB, alpine 8 MB | PASS |
