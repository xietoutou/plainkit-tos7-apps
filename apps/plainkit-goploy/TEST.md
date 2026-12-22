# Goploy 1.19.1 for TOS 7: test report

Package: `plainkit-goploy` (x86_64 only). Images, used unmodified and pulled from Docker Hub:
`zhenorzz/goploy:v1.19.1` (the project's own image, published for amd64 only), `mysql:8.4.13` and `alpine:3.25.0`
(Goploy: GPL-3.0).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the images are pulled, created and started. Goploy was used from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. A throwaway Alpine
container with sshd and rsync served as the target server, and a local bare git repository as the project source.
All projects, servers and people in the screenshots were made up for this test.

## Packaging notes

- Five containers, all running as 1000:1000 with all capabilities dropped and `no-new-privileges`. No container
  starts as root:
  - `plainkit-goploy-secrets` (alpine, 1000:1000, read-only root): creates the database passwords once, then idles.
  - `plainkit-goploy-etc` (the Goploy image, 1000:1000, read-only root): copies the image's `/etc` into `etc/` at
    every start and adds the line `goploy:x:1000:1000` (home `/data/home`) to `passwd` and `group`, then idles.
  - `plainkit-goploy-db` (MySQL 8.4, 1000:1000, binary log and performance schema off).
  - `plainkit-goploy-reset` (the MySQL image for its client, 1000:1000, read-only root): see Sign-in, then idles.
  - `plainkit-goploy` on 18214, the only published port (1000:1000, read-only root, `/tmp` on tmpfs).
- upstream's image runs Goploy as root on port 80. Here Goploy, git, rsync and ssh run as 1000:1000 from the
  start. OpenSSH's `ssh` needs a line for its uid in `/etc/passwd` ("No user exists for uid 1000" otherwise, so
  rsync transfers and git over SSH would fail): `plainkit-goploy` mounts the `etc/` copy made by
  `plainkit-goploy-etc` read-only on `/etc`. Nothing else in it is changed.
- First start: Goploy's own installer creates the tables, then the start command replaces the `goploy.toml` it
  wrote: port 18214, a random JWT key (upstream uses the time of day, and the key also signs the `extLogin`
  tokens), five failed sign-ins lock an account for 15 minutes (upstream writes 0, which locks at the first one),
  mode 600 (it contains the database password).
- A key pair `data/home/.ssh/id_ed25519` is created on first start, for the servers' `authorized_keys`.
- Files Goploy writes (checked-out projects, files sent to servers) use umask 022, so a web server on the target can
  read them. The secrets and markers are written with umask 077.
- Goploy asks api.github.com for a newer release at every start. `extra_hosts` points that name to 127.0.0.1, so
  it logs "Check failed" and does not call home. Git repositories on github.com are not affected.
- Sign-in: upstream's tables contain `admin` / `admin!@#`, and Goploy makes that account change its password at the
  first sign-in. Here:
  - `login/admin-password.txt` (mode 644, Username `admin`, random password) is written when missing. A missing or
    invalid Password line stops the start with a message. Passwords follow Goploy's own rule (8 to 16 characters,
    at least one letter and one digit, only the special characters its sign-in page accepts).
  - When the file differs from the last applied one (sha256 in `data/.plainkit/applied`), Goploy is started once
    on port 18299 (not published) and the start command signs in as admin and sets the password from the file
    with Goploy's own "sign in with a new password" call. It tries the password last set from the file, then
    upstream's initial one.
  - `plainkit-goploy-reset` makes the second case work when the password was changed in Goploy and then lost: when
    the file differs from the last applied one, it puts back upstream's initial password hash for user 1, makes
    it active and super manager. Goploy is not listening on 18214 until the new password is set.
- Health checks: the secrets exist, the `/etc` copy is ready, MySQL answers ping, the reset helper finished, Goploy answers `/` on 18214.

## Results (x86_64)

Package 1.19.1.1 (all containers non-root from the start, `/etc` copy from `plainkit-goploy-etc`): fresh install,
sign-in, rsync and SFTP deploys over SSH, password file changes, restart, kill, down and up, stop, logs and network
were run again on this version. The member and web terminal rows are from the 1.19.1 run (Goploy itself and its
settings are unchanged).

| Test | Result |
|---|---|
| Fresh install: all five containers healthy about 33 seconds after the first start. Goploy, MySQL and the helpers run as uid 1000 from the start (no container starts as root), CapEff 0, NoNewPrivs 1 (Goploy is PID 1 as user goploy). Writing to `/etc` or `/opt` in the Goploy container fails (read-only) | PASS |
| `login/admin-password.txt` created (mode 644). Sign-in with it works in the web page and through the API. upstream's `admin!@#` and wrong passwords are rejected | PASS |
| Server added with the generated key (check: "Connected"). Projects from a git repository deployed with rsync (OpenSSH as uid 1000) and with SFTP, build script and after-deploy script run, deploy state "Success". Files on the target are 644 | PASS |
| Web SSH terminal to the server opens and runs commands (WebSocket through the LAN address) | PASS |
| Member `mia` (role member): the first sign-in asks for a new password. Afterwards member list, adding a server and deploying are refused ("no permission") | PASS |
| Anonymous: `/user/info`, `/user/getList` and the other API calls return "Illegal request". The webhook and review callback addresses work without a sign-in by upstream design (noted in the app description) | PASS |
| Restart: healthy after 8 s, password kept | PASS |
| Password changed in Goploy, app restarted: the Goploy password stays | PASS |
| Password line then changed and the app restarted: the new password works, the old ones are rejected (if Goploy starts before the reset helper, the first try stops with a message and the next one succeeds, healthy after 30 s). Stop and start of the whole app with another new password: healthy, new password works | PASS |
| Invalid login file (password too short): the start stops with the message. With the file fixed it is healthy again | PASS |
| No password from the login file or of the database in the container logs. The database password is only in `goploy.toml` (600) and `secrets/` (600) | PASS |
| `docker kill` then start: healthy after 9 s. Compose down and up: healthy, projects there. `docker stop` 1 s, exit 0, Goploy logs a graceful shutdown | PASS |
| No connections from the containers except between themselves (80 s watch after a restart), the update check goes to 127.0.0.1. The web pages load only from the Goploy host | PASS |
| Memory: Goploy about 12 MB, MySQL about 200 MB. Images: Goploy 82 MB, MySQL 803 MB | PASS |
