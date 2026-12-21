# Weight Tracker 0.0.40 for TOS 7: test report

Package: `plainkit-weighttracker` (x86_64 only). Image, used unmodified and pulled from Docker Hub:
`yusseiin/weighttracker:v0.0.40` (the project's own image, Weight Tracker: MIT).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the image is pulled, the container is created and started. Weight
Tracker was used from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.
The entries and users in the tests and screenshots are made up (eight weeks of weight, water, steps and blood
pressure written by a script).

## Packaging notes

- One container, `1000:1000` (upstream's image starts as root to create a user for `PUID` / `PGID` and change the
  owner of `/app`, that step is skipped), all capabilities dropped, `no-new-privileges`, read-only root file system,
  `/tmp` is a tmpfs. All data is in `config/` (`/config`).
- Sign-in: upstream creates the account `admin` / `changeme` on the first start. Here the admin account is written
  to `config/users/users.json` before the app starts, from `login/login.txt` (644, a random password is written when
  the file is missing): `Username` (3 to 32 letters, digits, `_` or `-`) and `Password` (12 to 64 characters). The
  password is written as given and upstream turns it into a bcrypt hash the next time it reads the file, so right
  after the start one failed sign-in is sent to the app to make that happen at once. The known default password is
  never created. Later starts skip this, the password is then changed in the app.
- Broken user file: when upstream cannot read `users.json` it replaces it with `admin` / `changeme`. Here the file is
  checked at each start, if it cannot be read the app does not start and the log says to restore it from a backup
  (or delete it to create the admin account again from the login file).
- Forgotten password: user name and new password on the two lines and a line `Reset: yes`, then a restart. The
  password of that user is replaced, the session key `config/.session-secret` is deleted so that everybody is signed
  out, the line becomes `Reset: done` (or `Reset: failed, no user ...`, the app starts anyway).
- Session cookie: the routes that change the nickname or the user name always mark the new session cookie Secure,
  over plain HTTP the browser drops it (the sign-in route has the right rule: Secure only with
  `SECURE_COOKIES=true`). At each start the server code (`.next`, about 9 MB) is copied to `/tmp`, in the two routes
  `secure:!0` is replaced with the sign-in route's rule, the other files are linked. The start stops with a message
  if this does not apply to a later image.

## Results (x86_64)

| Test | Result |
|---|---|
| Fresh install: `login/login.txt` written, admin created, healthy after 10 s. The app process (next-server) uid 1000, CapEff 0, NoNewPrivs 1. The password in `users.json` is a bcrypt hash a moment after the start | PASS |
| Before signing in: entries, users, quote, settings, tokens and photos 401 (also paths with a dot, which upstream's middleware lets through, the routes check the session themselves). Wrong password 401, `admin` / `changeme` 401, the file's password signs in (also in the browser), admin rights | PASS |
| 50 weight entries with body fat, activity, sleep and notes, 21 days of water and steps, blood pressure readings: chart, history table, today's summary, settings, CSV export page, API tokens page. A second user (role user): own empty data, users page and creating users 403 | PASS |
| Nickname and user name changed in the app over HTTP: the new cookie has no Secure flag, the session goes on with the new name, the renamed user signs in with the new name | PASS |
| Password changed in the app: the new one works. File edited later without `Reset`: ignored, old password still works. Reset with the file: new password works, old password and the earlier session 401, `Reset: done`, the second user is kept. Reset for an unknown user: `Reset: failed, no user nobody`, the app starts. Bad user name and password `short1` in the file on a first start: message, no account written, the app does not start until the file is fixed | PASS |
| Broken `users.json`: the app does not start, message in the log, the file is left as it is (no `admin` / `changeme`). File restored: starts, sign-in works | PASS |
| Browser: signed in, chart, history, the changelog, settings, user management and API tokens contact only the app's host. No outgoing connections from the container during a 60 s watch | PASS |
| No passwords in the logs or in `docker inspect` | PASS |
| `docker restart`: healthy after 5.9 s. `docker stop` 0.5 s (exit 0). `docker kill` then start: 5.6 s. Compose down and up: 6.7 s, data and sign-in kept | PASS |
| Memory: about 60 MB. Image: about 131 MB download, 361 MB unpacked | PASS |

## aarch64: not offered

The project publishes the image for amd64 only, so this package is offered for x86_64 only.

## Notes for users

- The bug icon in the header is a link to the project's issue page on GitHub, opened only when you click it.
- Motivational quotes on the home page come from a list inside the app (Settings > Display), no site is contacted.
- Behind an HTTPS reverse proxy the session cookie can be marked Secure with `SECURE_COOKIES=true`.
