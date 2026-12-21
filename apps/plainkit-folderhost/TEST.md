# FolderHost 26.11.0 for TOS 7: test report

Package: `plainkit-folderhost` (x86_64 only). Images, used unmodified and pulled from Docker Hub:
`mertjsx/folderhost:v26.11.0` (the project's own image. Since 26.8.0 it is published for amd64 only) and
`alpine:3.25.0` (FolderHost: GPL-3.0).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the images are pulled, created and started. FolderHost was used from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. All files, users and names
in the tests and screenshots were made up for this test.

## Packaging notes

- Two containers, both `1000:1000`, read-only root file system, all capabilities dropped, `no-new-privileges`,
  `/tmp` on tmpfs:
  - `plainkit-folderhost-init` (alpine) writes the login file and `config.yml`, then idles.
  - `plainkit-folderhost` on 18217, the only published port. Upstream's image keeps the program in `/app` and its
    README mounts the data volume over `/app` (works only with a named volume). Here FolderHost runs with the
    working folder `/data` (the data volume) and starts `/app/folderhost` from the image.
- Admin account: FolderHost reads it from `config.yml` and copies it into its database at every start. Upstream
  writes `config.yml` with the password `123` when it is missing. Here the helper writes `config.yml` (600) first:
  upstream's default settings with port 18217, a 10 TB storage limit (with no limit at all, the code editor refuses
  to open files: upstream bug in the remaining-space check) and the account from `login/admin-password.txt` (644,
  Username `admin`, random password). At later starts only the admin name, password and port lines are set again.
  When the login file changes, `secret_jwt_key` is set back to `auto`, so FolderHost makes a new key and all
  sign-ins end. The helper also makes `data/host`, which FolderHost makes only together with a new `config.yml`.
- `api.folderhost.org` (the daily update check) points to 127.0.0.1 in the app container (`extra_hosts`).
- Services (programs started from `services.yml`) stay off, upstream's default.

## Results (x86_64)

| Test | Result |
|---|---|
| Fresh install: both containers healthy 10 seconds after the start, uid 1000, CapEff 0, NoNewPrivs 1 | PASS |
| Sign-in with the login file works. A wrong password and upstream's default `123` are rejected. After 6 wrong passwords: "Too many failed login attempts", 5 minutes | PASS |
| Files copied into `data/host` are listed. Folders opened, image preview, upload through the upload dialog (file arrives in `data/host/Documents`), code editor with a Python file | PASS |
| User `mia` made through the API, limited to one folder with read and download only: sees only that folder, `../` and `../config.yml` are refused (403), users, logs and delete are refused ("No permission") | PASS |
| Anonymous: every `/api/...` call returns 400 "authorization required". A token used with a different browser (User-Agent) is refused and dropped | PASS |
| Restart: healthy after 5 s, admin and `mia` sign in, files kept | PASS |
| Name and password changed in the file, restart: healthy after 5 s, the new pair works, the old name and an old token are rejected, `mia` still works | PASS |
| Invalid login file (password too short): the helper stops with the message, the app keeps the last settings. With the file fixed the app is healthy again | PASS |
| No password in the container logs | PASS |
| `docker kill` then start: healthy after 4 s. Compose down and up: healthy after 4 s, files there. `docker stop` takes about 0.6 s, exit 0 | PASS |
| `api.folderhost.org` resolves to 127.0.0.1 in the container, the update check gets "connection refused". No connections from the containers during a 60 s watch | PASS |
| Browser: the pages load from the FolderHost host plus `fonts.googleapis.com` (font stylesheet), the code editor also from `cdn.jsdelivr.net` (Monaco editor). Both come from upstream's web interface and are stated in the app description | NOTED |
| Memory: FolderHost about 70 MB, helper under 1 MB. Image: 30 MB | PASS |
