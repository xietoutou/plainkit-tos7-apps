# Espial 0.0.42 for TOS 7: test report

Package: `plainkit-espial` (x86_64 only). Images, used unmodified and pulled from Docker Hub:
`jonschoning/espial:0.0.42` (the project's own image, published for amd64 only) and `alpine:3.25.0`
(Espial: AGPL-3.0).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the images are pulled, created and started. Espial was used from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. All bookmarks and notes
in the screenshots were made up for this test (example.com, example.org and example.net addresses).

## Packaging notes

- Two containers, both `1000:1000`, read-only root file system, all capabilities dropped, `no-new-privileges`,
  `/tmp` on tmpfs:
  - `plainkit-espial-init` (alpine): Espial's image has only a minimal shell (cat, cp, ls, mkdir, rm, no echo or
    test), so this helper creates the session cookie key (`secrets/session_key`, 96 random bytes, base64, mode
    600), writes and checks the login file, then idles.
  - `plainkit-espial` on 18215, the only published port. SQLite database in `data/espial.sqlite3`.
- Settings: `ARCHIVE_BACKEND=disabled` (upstream's default, no Wayback Machine or ArchiveBox calls),
  `REQUEST_LOGGING=false` (otherwise every page with the client address is logged), `CLIENT_SESSION_KEY` from
  the secrets file (otherwise Espial writes `config/client_session_key.aes` into the image directory), umask 077.
- Sign-in: Espial has no sign-up page, accounts are made with upstream's `migration createuser`. Here:
  - `login/admin-password.txt` (mode 644, Username `admin`, random password) is written when missing. A missing or
    invalid line stops the helper with a message.
  - When the file differs from the last applied one (sha256 in `data/.plainkit/applied`), the helper leaves the
    name and password in `data/.plainkit/pending-*` (600). At its start Espial runs `migration createdb` and
    `migration createuser --userPasswordFile`, then deletes them. For an existing account the settings are read
    with `migration showuser` and passed again, because `createuser` would otherwise reset them.
  - New accounts start with "Default new bookmarks to Private" on.
- Health check: the image has no curl or wget, so the check reads `/proc/net/tcp` for the listening socket on 18215.

## Results (x86_64)

| Test | Result |
|---|---|
| Fresh install: both containers healthy about 10 seconds after the first start, uid 1000, CapEff 0, NoNewPrivs 1 | PASS |
| `login/admin-password.txt` created (mode 644). Sign-in with it works, a wrong password returns to the sign-in page. The new account has "private by default" on | PASS |
| 7 made-up bookmarks imported (`migration importbookmarks`, Pinboard JSON, 2 of them private), a note added in the web page. Lists, tags, notes and settings work | PASS |
| Anonymous: `/`, `/Settings` and `/add` redirect to the sign-in page. The account page `/u:admin` shows only the 5 public bookmarks, the private ones are not listed | PASS |
| Restart: healthy after 7 s, password kept | PASS |
| Password line changed, restart: healthy after 5 s, the new password works, the old one is rejected. The settings of the existing account stay as they were | PASS |
| Invalid login file (password too short): the helper stops with the message. With the file fixed the app is healthy again after 16 s | PASS |
| No password or session key in the container logs | PASS |
| `docker kill` then start: healthy after 6 s. Compose down and up: healthy, bookmarks there. `docker stop` takes under a second | PASS |
| No connections from the containers during an 80 s watch. The web pages load only from the Espial host | PASS |
| Memory: Espial about 22 MB, helper under 1 MB. Image: 136 MB | PASS |
