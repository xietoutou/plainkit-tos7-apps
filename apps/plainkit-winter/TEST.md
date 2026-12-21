# Winter CMS 1.2.15 for TOS 7: test report

Package: `plainkit-winter` (x86_64 only). Image, used unmodified and pulled from Docker Hub:
`wintercms/winter:1.2.15` (the project's own image, published for amd64 only, FrankenPHP with PHP 8.5, Winter CMS:
MIT). All three containers use this image.

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the image is pulled, the containers are created and started. Winter CMS
was used from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. All names,
addresses and files in the tests and screenshots were made up for this test. The pages in the screenshots are
Winter's own demo theme, and the picture was drawn for this test.

## Packaging notes

- Three containers, all `1000:1000` (the image's own user is 10000), all capabilities dropped, `no-new-privileges`,
  read-only root file system, `/tmp` on tmpfs:
  - `plainkit-winter-setup` copies Winter CMS from the image into `winter/` on the first start (about 100 MB),
    creates the application key in `secrets/app_key` (owner-only), then idles. The copy is what lets the backend
    edit themes and install plugins, as on a normal install.
  - `plainkit-winter-init` creates the SQLite database on the first start, runs Winter's migrations at every start
    (so an update or a newly added plugin gets its tables), applies the login file, then idles.
  - `plainkit-winter`: upstream's entrypoint and FrankenPHP (Caddy with PHP) on port 8000, published as 18224. It
    waits until the helper has set up the database. Caddy's admin endpoint is off.
- FrankenPHP is started through the system's program loader (`/lib64/ld-linux-x86-64.so.2`). The image gives the
  binary the file capability to bind low ports, and the kernel refuses to start such a binary in a container
  without capabilities ("Operation not permitted"). Started through the loader it runs with no capabilities, and
  port 8000 needs none.
- Two changes are made to the copy in `winter/`, both on the first start only:
  - `config/cms.php`: `'twigNoCache' => true`. Upstream's `{% snowboard %}` tag (used by the demo theme) writes the
    address of the first visitor into the compiled template, so a page opened later with another address (LAN IP,
    host name) loaded its scripts from the first address, 127.0.0.1 in one test. With the change every page follows
    the address it is opened with. Cost: about 5 ms per page.
  - `modules/backend/models/User.php`: backend avatars without an uploaded picture show a built-in grey placeholder
    instead of an image from www.gravatar.com.
- Login file `login/admin-password.txt` (644, Username `webmaster`, random password). On the first start the
  account `admin` that Winter's installer creates with a random password is renamed to that name, so no account
  with an unknown password is left and Winter's "default backend user" warning does not show. When the file changes,
  the helper uses Winter's own user model to set the password, makes the account an activated superuser with the
  Developer role (creating it if needed), clears its persist code (which signs it out everywhere) and removes its
  failed sign-in lock. The line with the installer's random password is left out of the log.
- E-mail: upstream's default mailer writes mail to the log, so nothing is sent until a mail server is set in the
  backend. Everything else is upstream's default.

## Results (x86_64)

| Test | Result |
|---|---|
| Fresh install: all three containers healthy after about 20 s (image already pulled), copy and both changes done, uid 1000, CapEff 0, NoNewPrivs 1. `secrets/` files and the SQLite database are owner-only | PASS |
| Backend sign-in with the login file works in the browser from the LAN IP, a wrong password is refused, anonymous visitors are sent to the sign-in page | PASS |
| Dashboard: "Your Winter CMS installation is configured correctly", no warnings | PASS |
| Links, styles and scripts follow the address used (checked with three different Host names on the same instance) | PASS |
| The browser contacts only the app's host on the website and on the backend pages tried (dashboard, theme editor, media, settings, updates, administrators, my account) | PASS |
| Theme editor: a page saved in the browser is written to `winter/themes/demo/pages/`. AJAX framework demo on the website answers (15 + 27 = 42) | PASS |
| Picture uploaded in the media manager: stored in `winter/storage/app/media/` and listed | PASS |
| Restart of the whole app: healthy again after about 6 s, session kept, nothing applied again | PASS |
| Password changed in the file, restart: the new password works, the old one is refused and the session opened before is signed out | PASS |
| A different name in the file: that superuser is created and can sign in, the first one keeps its session | PASS |
| Six wrong passwords lock the account (upstream throttling), a new password in the file lifts the lock | PASS |
| Invalid login file (password too short, password with a space, name too short, Password line missing): the helper stops with the message, the website keeps running. With the file fixed it is healthy again | PASS |
| Login file deleted: a new one with a new random password is written and applied, sign-in with it works | PASS |
| No password or application key in the container logs | PASS |
| `docker kill` then start: answering after 0.9 s. All containers started at once (as after a NAS restart): answering after 0.3 s, all healthy. Compose down and up: answering again, content and accounts there. `docker stop` 0.4 s (Winter), 0.5 s (helper), 0.4 s (setup), all exit 0 | PASS |
| Connections: during a 60 s watch while browsing the backend and the website, only the incoming browser connections. Updates & Plugins connects to wintercms.com only when an administrator checks for updates or installs something there (not done in the test) | PASS |
| Memory: Winter about 155 MB, helpers under 1 MB. Image: 432 MB download, 1.19 GB unpacked. `winter/` about 100 MB | PASS |

## Screenshots

`screenshots/`: 01 the website (demo theme), 02 the backend dashboard, 03 the theme editor, 04 the media manager
with an uploaded picture, 05 administrators, 06 the AJAX framework demo after a calculation, 07 the backend sign-in
page.
