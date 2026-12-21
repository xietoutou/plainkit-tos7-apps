# Cashbook 4.3.14 for TOS 7: test report

Package: `plainkit-cashbook` (x86_64 and aarch64). Images, used unmodified and pulled from Docker Hub:
`dingdangdog/cashbook:4.3.14` (the project's own multi-arch image, Cashbook: MIT), `postgres:18.7-alpine3.25` (database)
and `alpine:3.25.0` (writes the generated secrets once).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the images are pulled, the containers are created and started. Cashbook
was used from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. The users,
books, entries and the receipt picture in the tests and screenshots are made up (the receipt was drawn for the test).

## Packaging notes

- Three containers, all `1000:1000`, all capabilities dropped, `no-new-privileges`:
  - `plainkit-cashbook-secrets` writes `secrets/db_password` and `secrets/auth_secret` (24 random bytes each, mode
    600) when they are missing, then idles. The other two wait for it.
  - `plainkit-cashbook-db`: PostgreSQL 18 with its data in `db/`, password from `POSTGRES_PASSWORD_FILE`, reachable
    only on the stack's network.
  - `plainkit-cashbook`: read-only root file system, `/tmp` as tmpfs, receipt pictures in `data/`, `secrets/`
    mounted read-only.
- Admin back end sign-in: upstream's image has a fixed `admin` / `123456` back end account (`NUXT_ADMIN_USERNAME`,
  `NUXT_ADMIN_PASSWORD` as a SHA-256 hash) and a fixed token key (`NUXT_AUTH_SECRET=auth123`). Here the account comes
  from `login/admin-password.txt` (644), which gets a random password when it is missing and is read at every start
  (the entrypoint computes the hash), and the token key is the generated `secrets/auth_secret`. A malformed file
  stops the app with a message.
- Registration: upstream's `/api/register` creates an account even when registration is switched off in the back
  end (only the link on the sign-in page is hidden). The entrypoint adds a check of that setting to the copy of the
  handler, so registration works only while the admin switches it on.
- Book ownership: upstream's API checks only that the sign-in token is valid, not that the book in the request
  belongs to the user, so any user who knows or guesses a book ID (they are short and partly sequential, such as
  `1-zLIMKl0M`) could read, change or delete the entries of other users' books and see their receipt pictures. The
  entrypoint adds a check to the copy of the server's auth middleware: a `bookId` in the query or body must be one
  of the user's own books or a book shared with them, and receipt picture names must be plain file names that belong
  to an entry of such a book. The receipt upload handler gets the same book check. The book sharing feature (share
  key) keeps working.
- Update check: the pages ask GitHub's releases API for a newer version. The URL in the page script is replaced
  with a local path of the same length (Nitro serves the files with a precomputed length), which answers 404, so no
  update notice and no request to GitHub. Updates come through the App Center.
- The server files are copied to `/tmp/app` at each start and changed there (the image is not modified). The
  entrypoint checks every change and stops with a message if upstream's files no longer match.

## Results (x86_64)

| Test | Result |
|---|---|
| Fresh install: secrets and `login/admin-password.txt` written, database migrated, healthy after about 23 s (database first start). Processes in all three containers uid 1000, CapEff 0, NoNewPrivs 1. Root file system read-only, `data/` writable. Secrets 600, login file 644 | PASS |
| Admin back end: sign-in with the file's password works, a wrong password and upstream's default `admin` / `123456` are refused, the admin API without the token header is refused. Users added in the back end can sign in on the main page | PASS |
| Registration: `POST /api/register` refused while off. Switched on in the back end: works (user `carol` created). Switched off again: refused again | PASS |
| Book ownership: before the change, user `bob` could page through `alice`'s entries by book ID. With the package: refused for every route tried (body, query, unusual content type, `bookId` as an object, add, change, delete), Alice's own requests work | PASS |
| Receipt pictures: Alice uploads to her entry and sees it in the list and the viewer. Bob's upload to her book and an upload with a `../` book ID are refused. Showing and deleting pictures with `../` names (also URL-encoded) refused, the login file intact | PASS |
| Sharing: Alice shares the book, Bob joins with the share key, then sees the entries and the receipt and can add entries. Carol (not joined) is refused, also for the picture | PASS |
| Pages: sign-in, book choice, calendar, analysis charts, entries, budget with fixed expenses, receivables, books, types, admin users, books and settings work | PASS |
| Admin sign-in file: user name and password changed, restart: the new ones work, the old password and the old admin token are refused. Bad password (`short`): the message, the app does not start until the file is fixed. File deleted: a new random password is written at the next start and works | PASS |
| Backup and restore in the back end (Settings > Backup and restore): data export and import (entries restored after one was deleted, users can still sign in, registration still off), picture export and import. A zip with `../../login/evil.txt` writes only `images/evil.txt` (upstream uses the base name) | PASS |
| Browser: signed in as user and as admin and signed out, it contacts only the app's host (no GitHub) | PASS |
| Connections: outgoing only from the app to its database | PASS |
| No passwords, hashes or tokens in the logs of the three containers | PASS |
| `docker restart`: answering after 1.5 s, the user's session survives. `docker kill` then start: 1.8 s. `docker stop` 0.6 s, exit 0. Compose down and up: healthy after 22.6 s, data kept (23 entries, pictures) | PASS |
| Memory: about 80 MB app plus 26 MB database. Images: about 62 MB download, 182 MB unpacked for Cashbook | PASS |

## aarch64

The arm64 variants of the three images (`docker image inspect` reports arm64) were installed the same way under QEMU
user-mode emulation from a fresh, empty data directory: healthy after 34 s, `uname -m` aarch64 in all three
containers, uid 1000, CapEff 0. The admin password file was written, the back end sign-in worked, users were added,
a book and an entry were created. Bob was refused Alice's book (`Forbidden: this book is not yours`), registration
was refused, the update check URL was replaced in the page script, the sign-in page answered 200.

## Notes for users

- The interface is in Chinese only.
- The admin back end is at `/admin`. Users are added there (or registration is opened for a while).
- `secrets/` holds the database password and the token key: keep it with the backups, do not share it.
