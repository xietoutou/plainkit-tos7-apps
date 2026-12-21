# GitSave 1.4.0 for TOS 7: test report

Package: `plainkit-gitsave` (x86_64 only). Image, used unmodified and pulled from Docker Hub:
`timwitzdam/gitsave:1.4.0` (the project's own image, published for amd64 only) (GitSave: Apache-2.0).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the image is pulled, the containers are created and started. GitSave was
used from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. The repositories
were served by a local Git server made for this test (two made-up repositories). All names in the tests and
screenshots were made up for this test.

## Packaging notes

- Two containers from the same image, both `1000:1000`, read-only root file system, all capabilities dropped,
  `no-new-privileges`, `/tmp` on tmpfs:
  - `plainkit-gitsave-init` makes the secrets and the login file, creates or updates the database tables, sets the
    account, then idles.
  - `plainkit-gitsave` on 18218, the only published port.
- Upstream starts with `npx prisma db push && npx tsx backend/server.ts`. `npx` asks the npm registry for a newer npm
  and `prisma db push` rewrites its client inside the image, which fails on a read-only root. Here the helper runs
  `prisma db push --skip-generate` with node directly, and the app starts `tsx` with node directly.
- Account: upstream lets the first visitor of `/setup` create the account. Here the helper writes
  `login/admin-password.txt` (644, Username `admin`, random password) and creates that account (bcrypt, as GitSave
  does) before the app starts, so `/setup` only leads to sign-in. When the file changes, the account in the file is
  created or its password set. A password changed inside GitSave is kept until the file is edited.
- `ENCRYPTION_SECRET` (encrypts saved access tokens) is made once in `secrets/` (600). The key that signs sign-ins is
  the sha256 of `secrets/jwt_base` and the login file, computed by the app container at its start (login file mounted
  read-only), so editing the file signs out every browser even when both containers restart at the same moment.
  Neither value is in the container environment shown by `docker inspect`.

## Results (x86_64)

| Test | Result |
|---|---|
| Fresh install: both containers healthy 10 seconds after the start, uid 1000, CapEff 0, NoNewPrivs 1 | PASS |
| Sign-in with the login file works, a wrong password gets 401 | PASS |
| Anonymous: `/setup` and `/dashboard` redirect to sign-in, `/api/...` returns 401, registering while an account exists is refused (redirect, no account made) | PASS |
| Two schedules added for repositories on the local Git server, "back up now" and the schedule both make a mirror copy in `backups/` with all commits, history shows the runs | PASS |
| Restart: healthy after 4 s, sign-in kept, schedules kept | PASS |
| Password changed in the file, restart: the new password works, the old one gets 401 and an old sign-in gets 403, schedules and backups kept | PASS |
| A different name in the file: that account is created too, the first one stays | PASS |
| Invalid login file (password too short): the helper stops with the message. With the file fixed the app is healthy again | PASS |
| No password, secret or token in the container logs or `data/logs` | PASS |
| `docker kill` then start: healthy after 3 s. Compose down and up: healthy, backups there. `docker stop` takes about 0.5 s (exit 143, node ends on SIGTERM) | PASS |
| No connections from the containers during a 60 s watch except to the Git server of the added repositories | PASS |
| Browser: the pages load only from the GitSave host. The About page under Settings asks `api.github.com` for the newest release from the browser (it shows "Version: 1.3.6" because upstream's version label was not raised in 1.4.0). Stated in the app description | NOTED |
| The image has no `ssh` and no `smbclient`: repositories work over HTTP and HTTPS, SSH addresses and the SMB storage target do not. Stated in the app description | NOTED |
| Memory: GitSave about 80 MB, helper under 1 MB. Image: 552 MB | PASS |
