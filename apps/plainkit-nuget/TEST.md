# nuget-server 1.14.0 for TOS 7: test report

Package: `plainkit-nuget` (x86_64 and aarch64). Image, used unmodified and pulled from Docker Hub:
`kekyo/nuget-server:1.14.0` (the project's own multi-arch image, nuget-server: MIT).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the image is pulled, the container is created and started. The server
was used from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. The
packages in the tests and screenshots are made up: six invented packages (`Larkspur.Text`, `Fernway.Config`,
`Thistle.Units` and others, 13 versions, one prerelease, with dependencies, icons and readmes) built by a script for
the test, with a placeholder instead of a real assembly.

## Packaging notes

- One container, `1000:1000` (upstream's image uses its own user 1001), all capabilities dropped,
  `no-new-privileges`, read-only root file system, `/tmp` is a tmpfs. Packages are in `packages/` (`/packages`),
  settings and users in `data/` (`/data`).
- Sign-in: upstream starts with `authMode` none, anybody who can reach the server can read and publish packages.
  Here `data/config.json` is written on the first start with `authMode` full (sign-in for the web UI and the feed)
  and a random session secret (so sessions are signed with a key of this install). The admin account is created
  from `login/login.txt` (644, a random password is written when the file is missing): the account is made with a
  random password, then upstream's own `--password-reset` command sets the file's password, so upstream's
  password rules (strength check) apply to it too. A weak password is refused with a message and nothing is
  created. Users can switch to `authMode` publish in `config.json` (reading without sign-in, publishing with it).
- Forgotten password: upstream's `--password-reset` command is run at the start when the login file has a line
  `Reset: yes` (with the user name and new password), then the line becomes `Reset: done` or
  `Reset: failed, see the app log` (with the reason in the log, the app starts anyway).
- Web font: the UI page links the Roboto font from `fonts.googleapis.com`. At each start the app (`/app/dist`,
  about 4 MB) is copied to `/tmp`, these lines are removed from the page and the app is started from the copy
  (`node_modules` is linked, not copied). The start stops with a message if this ever does not apply.

## Results (x86_64)

| Test | Result |
|---|---|
| Fresh install: `config.json` and `login/login.txt` written, admin created, healthy after 10 s. uid 1000, CapEff 0, NoNewPrivs 1, `authMode: full` in the log | PASS |
| Before signing in: `/v3/index.json` 401, publishing 401, user management 401, the UI shows the sign-in form. Wrong password 401, the UI password is not accepted as a feed password (401) | PASS |
| Signed in (API and browser), API passwords made (`laptop`, `build server`). 13 packages published with an API password (201), the same version again is ignored, a file that is not a package is 400 | PASS |
| NuGet V3 flow as a client does it: service index (resource addresses follow the address the client used, checked with another host name), search with prereleases, version list, download of a `.nupkg` (identical to the uploaded file), registrations. Download without sign-in 401, `..` in package paths 404 | PASS |
| Users: `read` user can read the feed, publishing 403, user management 403. `publish` and `read` users added through the user management | PASS |
| `authMode` publish in `config.json`: index and downloads without sign-in 200, publishing and user management still 401. Back to full: 401 | PASS |
| Password changed in the UI: new one works, old one 401. File edited later without `Reset`: ignored. Reset with the file: new password works, old one 401, API passwords keep working, `Reset: done`. Reset with `password1234` (too weak) or an unknown user: the reason in the log, `Reset: failed, see the app log`, the app starts. Password `short`: message, the app does not start until the file is fixed | PASS |
| First start with a weak password in the file: refused with upstream's reason, no `users.json`, then with a good password and the user name `kim.lee`: that admin is created | PASS |
| Browser: signed in, all pages and dialogs contact only the app's host, the page has no font link. No outgoing connections from the container during a 60 s watch | PASS |
| No passwords, API passwords or the session secret in the logs or in `docker inspect` | PASS |
| `docker restart`: healthy after 5.9 s. `docker stop` 0.6 s (exit 0). `docker kill` then start: 6.0 s. Compose down and up: 6.7 s, packages and users kept (sessions are kept in memory by upstream, so signing in again is needed after a restart) | PASS |
| Memory: about 75 MB. Image: about 160 MB download, 500 MB unpacked | PASS |

## aarch64

The arm64 image (pulled by its digest from the multi-arch index, `docker image inspect` arm64) was installed the same
way under QEMU user-mode emulation from a fresh, empty data directory: `uname -m` aarch64 and the `node` binary is
an AArch64 ELF file, healthy after 18 s, uid 1000, CapEff 0. config.json, login file and admin were created, the
feed was 401 without sign-in, sign-in worked, an API password was made, a package was published, found by search
and downloaded, the page had no font link, then a reset with the file worked (new password signs in, the old one
401, `Reset: done`).

## Notes for users

- NuGet clients sign in with the user name and an API password from the user menu, not with the web password. Over
  plain HTTP `dotnet` needs `--allow-insecure-connections` (or `allowInsecureConnections` in `nuget.config`).
- Publishing is by HTTP POST of the `.nupkg` file (as upstream documents), `dotnet nuget push` is not supported by
  upstream.
