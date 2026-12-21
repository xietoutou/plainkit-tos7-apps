# Raytha 2.0.1 for TOS 7: test report

Package: `plainkit-raytha` (x86_64 only). Images, used unmodified and pulled from Docker Hub:
`raythahq/raytha:2.0.1` (the project's own image, published for amd64 only, Raytha: MIT),
`postgres:18.7-alpine3.25`, `nginxinc/nginx-unprivileged:1.31.7-alpine3.24` and `alpine:3.25.0`.

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the images are pulled, the containers are created and started. Raytha
was used from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. All names,
addresses and files in the tests and screenshots were made up for this test. The posts and pages in the screenshots
are the sample content Raytha creates at setup, and the picture was drawn for this test.

## Packaging notes

- Five containers, all `1000:1000`, all capabilities dropped, `no-new-privileges`; all but PostgreSQL with a
  read-only root file system:
  - `plainkit-raytha-secrets` (alpine) creates the database password, then idles.
  - `plainkit-raytha-db`: PostgreSQL 18.
  - `plainkit-raytha`: upstream's ASP.NET app on port 8080 inside the app network only. The connection string is
    built from the password file at start. `ENFORCE_HTTPS=false` (upstream otherwise redirects to HTTPS, which is not
    served on the LAN). Local file storage in `uploads/`, 20 MB per file (upstream's limit). The totals for files and
    for the database are raised from upstream's 1 GB to 10 GB each. Upstream applies its migrations at start.
  - `plainkit-raytha-init` (PostgreSQL image, for psql) waits until the database and Raytha answer, then applies the
    login file, then idles. The wait also covers a NAS restart, when Docker starts all containers at once.
  - `plainkit-raytha-web` (nginx) on 18223, the only published port, in front of Raytha. It removes the `Secure` flag
    from Raytha's cookies (upstream sets it even on plain HTTP, where browsers would then drop the cookie and signing
    in would fail) and removes the Google Fonts links from the administration page (the system font is used). It
    resolves the app's name at request time, so it starts even before the app does.
- First administrator: on the first start the helper calls upstream's own first-time setup
  (`POST /raytha/api/auth/setup`) with the address and password from `login/admin-password.txt` (644, Email
  `admin@example.com`, random password). The web server starts only after the helper is healthy, so nobody else can
  do the setup first. Website URL is set to `http://127.0.0.1:18223` at setup. Raytha uses it only in e-mails, and the
  notes say to change it together with the mail server.
- Login file: when it changes, the helper sets the account's password the way Raytha stores it (SHA-256 of the
  password and a new random 16-byte salt), makes it an active administrator with the Super Admin role, and creates it
  with the same fields as upstream's setup when the address is new. Lines are checked first (e-mail address, password
  10 to 128 characters without spaces, quotes or backslashes).
- Known upstream limit: Raytha's sign-in cookies have no server-side revocation, so a new password does not end
  sign-ins already open in other browsers. The notes say so.
- Public sign-up of website members (`/account/create`) is upstream's default and stays on. Members cannot use the
  administration.

## Results (x86_64)

| Test | Result |
|---|---|
| Fresh install: all five containers healthy after about 35 s, first administrator created by upstream's setup, uid 1000, CapEff 0, NoNewPrivs 1. The files in `secrets/` are owner-only | PASS |
| Sign-in with the login file works in the browser over plain HTTP from the LAN IP, a wrong password is refused (401). The sign-in cookie comes without `Secure` | PASS |
| The browser contacts only the app's host on the public website and on the administration pages tried (dashboard, content types, media, themes, configuration). The Google Fonts links are gone from the administration page | PASS |
| Links in the administration and on the website are relative and follow the address used | PASS |
| Image uploaded on the Media page: stored in `uploads/user-uploads/`, shown in the library and served on the website | PASS |
| A visitor signs up on the website: a member account is created, the member cannot sign in to the administration (403) | PASS |
| Restart of the whole app: answering after about 3 s and healthy after about 9 s, session kept, nothing applied again | PASS |
| Password changed in the file, restart: the new password works, the old one is refused (401). A session opened before stays signed in (upstream limit, documented) | PASS |
| A different address in the file: that administrator is created with the Super Admin role and can use the administration, the first one keeps working | PASS |
| Invalid login file (password too short, password with a space, invalid e-mail address, Password line missing): the helper stops with the message, the site keeps running with the last accounts. With the file fixed it is healthy again | PASS |
| Login file deleted: a new one with a new random password is written and applied, sign-in with it works | PASS |
| No password in the container logs | PASS |
| `docker kill` then start: Raytha answering after 3 s, PostgreSQL after 1 s. All containers started at once (as after a NAS restart): healthy, answering after 3 s. Compose down and up: answering again, content and accounts there. `docker stop` 0.6 s (web), 0.4 s (helper), 0.5 s (Raytha), 0.4 s (PostgreSQL), 0.4 s (secrets), all exit 0 | PASS |
| Connections: during a 60 s watch while browsing, only connections inside the app network (nginx to Raytha, Raytha to PostgreSQL) | PASS |
| Memory: Raytha about 130 to 170 MB, PostgreSQL about 35 to 65 MB, nginx about 3 MB, helpers under 1 MB. Images: Raytha 374 MB, PostgreSQL 316 MB, nginx 61 MB, alpine 8 MB | PASS |

## Screenshots

`screenshots/`: 01 the public website, 02 posts in the administration, 03 the post editor, 04 the media library with
an uploaded picture, 05 site pages, 06 the public posts page, 07 the administration sign-in page.
