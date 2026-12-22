# openNAMU 4.22.0.4 (package 4.22.0.4.1) for TOS 7: test report

Package: `plainkit-opennamu` (x86_64 and aarch64). Images, used unmodified and pulled from Docker Hub for amd64 and
arm64:

- `opennamu/opennamu:v4.22.0.4`: openNAMU v4.22.0.4 (https://github.com/openNAMU/openNAMU, BSD-3-Clause), the image
  the project publishes (one Go binary on Debian slim).
- `keinos/sqlite3:3.55.0`: Alpine with the sqlite3 shell, writes the owner account and the first-start settings.

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the images are pulled, created and started. The wiki was driven with a
real browser (Chromium through Playwright) at the machine's LAN address, so the page is not a secure context, the same
as `http://NAS-IP:18208`. The test script is `tools/opennamu_test.py`.

## Packaging notes

- Two containers, both running as `1000:1000` with a read-only root file system, all capabilities dropped and
  `no-new-privileges` (`CapEff` 0), `/tmp` on tmpfs. Both keep running (no one-shot container).
  - `plainkit-opennamu-setup` (sqlite3): writes `login/admin-password.txt` (644) with `admin` and a random password
    when it is missing. openNAMU makes the first account that registers the wiki owner, so on a new install anybody
    on the network could take that role. The setup container therefore creates the `user_set` table with the
    columns openNAMU uses (openNAMU adds the rest of its tables and columns itself, `create table if not exists`)
    and inserts the account as `owner` with openNAMU's default hash (sha3-256, `encode` = `sha3`) before the wiki
    starts. When the file differs from the last applied one (sha256 in `data/.plainkit/applied`) the account gets
    the password from the file (created as owner when that user name does not exist) and its two-factor rows are
    removed. A password changed in the wiki is kept until the file is edited again. The user name is limited to
    letters and digits and the password is only written as its hash, so nothing from the file reaches the SQL text.
    Everything it writes besides the login file is 600/700 (`umask 077`), like openNAMU's own files.
  - Once, after openNAMU has created its database (`data/.plainkit/seeded`): the group `ip` (visitors without an
    account) gets `captcha_pass`, the site language is set to `en-US` (upstream default `ko-KR`) and
    `password_min_length` to 10. openNAMU sets its ALTCHA CAPTCHA (`altcha_high`) on every new install and puts it on
    sign-in, registration and anonymous edits. The ALTCHA widget needs a secure context: at `http://NAS-IP` it shows
    "Secure context (HTTPS) required." and nobody can sign in, not even the owner (checked before the change). The
    CAPTCHA provider cannot be turned off (an empty provider is reset to `altcha_high` on start), the group setting
    is the only switch. Signed-in users already have `captcha_pass` upstream. The owner can remove it again under
    `/auth/list` > ip (CAPTCHA pass authority) when the wiki is served over HTTPS.
  - `plainkit-opennamu` (port 3000 inside, 18208 on the NAS) waits for the setup container to be healthy. Data in
    `data/` (`/data`, the image's `HOME`): `data.db` (SQLite, WAL), uploaded files (stored in the database by
    default on new installs), search indexes in `data/data/` and state files.
- Health check: `/api/version` answers 200 (bash `/dev/tcp`, the image has no curl or wget) and
  `data/.plainkit/seeded` exists.
- The binary self-updater is off by default upstream and the image is read-only, the external link checker is off
  by default. Sessions are kept in memory, users sign in again after a restart.

## Package 4.22.0.4.1: welcome FrontPage

The address of the wiki redirects to `/w/FrontPage`, and on a new wiki that page does not exist, so openNAMU answers
it with HTTP 404 ("this page does not exist"). Opening the app right after installation therefore showed a 404
status. Since 4.22.0.4.1 the setup container writes a short welcome FrontPage once (revision 1 by the owner account,
marker `data/.plainkit/frontpage`) when the wiki has none, and the wiki's health check waits for it.

| Check (x86_64) | Result |
|---|---|
| Fresh install, open `http://<LAN-IP>:18208/` | healthy after 10 s, redirect to `/w/FrontPage`, HTTP 200, welcome text shown (4.22.0.4: HTTP 404) |
| FrontPage edited as owner | saved as r2, history shows r1 and r2, found by full-text search (`/search_data/`) |
| Restart, down and up | healthy after 4 s, FrontPage not written again (still 2 revisions) |
| Upgrade: 4.22.0.4 installed first (root answers 404), then 4.22.0.4.1 | welcome FrontPage written once, root answers 200 |
| Stop and start | stop in 1 s, healthy after 4 s |
| aarch64 (arm64 images under QEMU, `uname -m` aarch64, uid 1000): fresh install, open the address | healthy after 10 s, welcome FrontPage written, HTTP 200 |

## x86_64 results

| Check | Result |
|---|---|
| First start | both containers healthy after 10 s, `admin` is `owner`, `ip` has `captcha_pass`, language `en-US` |
| Sign in at the LAN address (not a secure context) | works with the login file, no CAPTCHA widget, wrong password refused ("Password does not match.") |
| Page with headings and a table, saved | shown with table of contents, found by full-text search (`/search_data/photo`) and title search |
| Register a second account without signing in | works without CAPTCHA, the account is `user`, a 6-character password is refused ("Minimum number of characters: 10") |
| Edit without an account | saved, recorded with the visitor's IP (upstream default, said in the app description) |
| Upload a PNG | `file:rack-diagram.png`, 480x300, served from `/image/...` |
| Change password in User settings (`/change/pw`) | new password works, old one refused |
| Stop and start (down, up) | down in 1 to 2 s, healthy after 4 s, password changed in the wiki kept, pages and file kept |
| New Password line in the login file, restart | "password from login/admin-password.txt applied to admin", new password works, the password set in the wiki is refused, second account unchanged |
| Login file with a 5-character password | setup prints what the file needs and exits, the wiki is not started. After fixing the file and starting again: healthy after 3 s |
| File modes | `data.db`, `-wal`, `-shm`, `.plainkit/` 600/700, login file 644 |
| Memory | wiki 23 MB after start, 35 MB after the tests, setup under 1 MB |
| User and capabilities | uid 1000 and `CapEff` 0 in both containers |
| Outbound connections from the server | none (only the health check on 127.0.0.1) |
| Logs | no error lines, no password in any log |

In the browser every page loads scripts and styles from cdn.jsdelivr.net (KaTeX), cdnjs.cloudflare.com
(highlight.js, Monaco CSS), code.iconify.design and api.iconify.design (icons) and the X widget script from
platform.twitter.com. They are written into the page head by the binary (`route/tool/ui.go`), so the package cannot
remove them. Said in the app description and the privacy note.

## aarch64 results

The arm64 images (`docker image inspect` reports arm64 for both) were installed the same way under QEMU user-mode
emulation (binfmt). `uname -m` is aarch64 in both containers, both run as uid 1000.

| Check | Result |
|---|---|
| First start | healthy after 7 s, owner account, group and language settings as on x86 |
| Sign in, wrong password, page edit, full-text search, registration without CAPTCHA, anonymous edit, upload | same results as on x86 |
| Password changed in the wiki, stop and start | down in 2 s, healthy after 4 s, password and data kept |
| New Password line in the login file, restart | applied, new password works, old one refused |
| Memory (under emulation) | wiki about 100 MB, setup under 8 MB |

## Known limits

- Like a public wiki, visitors can read and edit pages and register without an account (upstream default, said in
  the app description with where to change it).
- The login file keeps the last password written to it. After a change in the wiki it is out of date until edited.
- The site language is English. Korean and Japanese can be chosen per user, there is no Chinese translation.
