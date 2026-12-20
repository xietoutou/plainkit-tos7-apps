# Ralph 20261216.1 for TOS 7: test report

Package: `plainkit-ralph` (x86_64 only). Images, used unmodified and pulled from Docker Hub:
`allegro/ralph:20261216.1` and `allegro/ralph-static-nginx:20261216.1` (the project's own images, published for
amd64 only), `mysql:8.4.13`, `valkey/valkey:9.2.2-alpine3.25` and `alpine:3.25.0` (Ralph: Apache-2.0).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the images are pulled, created and started. Ralph was used from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. All assets, people and
files in the screenshots were made up for this test.

## Packaging notes

- Five containers, all `1000:1000`, all capabilities dropped, `no-new-privileges`:
  `plainkit-ralph-secrets` (alpine: creates the database, Valkey and Django secrets once, then idles),
  `plainkit-ralph-db` (MySQL 8.4, utf8mb4 as in upstream's compose, binary log and performance schema off),
  `plainkit-ralph-redis` (Valkey with a password, append-only file, read-only root),
  `plainkit-ralph` (Ralph on gunicorn, port 8000 inside the network only, read-only root, `/tmp` on tmpfs) and
  `plainkit-ralph-web` (upstream's static-files nginx image on 18213, the only published port, read-only root).
- upstream's entry script is not used: it edits the files in `/etc/ralph` and starts gunicorn as root (which then
  switches to its own user). The start command sets the same settings as environment variables, runs the
  migrations and the sitetree sync of upstream's `init` / `upgrade` at every start, and starts gunicorn (2 workers)
  and an RQ worker for the queues `ralph_async_transitions`, `ralph_switchports` and `default`. upstream's compose
  starts no worker. The PDF queue needs upstream's separate `inkpy` service, which is not on Docker Hub.
- nginx: its own config in `/tmp` (the image's config needs root and port 80). upstream's config also serves the
  upload folder as `/media` without a sign-in: left out, Ralph serves attachments itself. Ralph's attachment view
  (`/attachment/<id>-<name>`) does not check the sign-in (upstream `TODO: respect permissions`), so nginx first asks
  `/api/` with the same session cookie or API token (`auth_request`) and sends visitors without a session to the
  sign-in page.
- Logging: `LOGGING_RALPH_LEVEL` and `LOGGING_DJANGO_REQUEST_LEVEL` are `ERROR`. With upstream's `WARNING`, the
  metrics middleware writes every SQL statement of each page with more than 25 queries (with user name and path)
  to `logs/ralph.log`: 420 KB after 15 minutes of testing. No access log.
- Sign-in: upstream's `init` creates the superuser `ralph` / `ralph`. Here:
  - `login/admin-password.txt` (mode 644, Username `admin`, random password) is written when missing. A missing or
    invalid line stops the start with a message.
  - When the file differs from the last applied one (sha256 in `data/.plainkit/applied`), the account gets the
    password from the file and is made an active superuser (Django `set_password`), or is created when the name is
    new. The password is only passed in the environment of that one Python command, never on a command line.
- Health checks: Ralph answers `/login/` on 8000 and the login file was applied, nginx answers `/login/` and a
  static file on 18213.

## Results (x86_64)

| Test | Result |
|---|---|
| Fresh install: all five containers healthy about 2 minutes after the first start (MySQL setup and migrations), every container uid 1000, CapEff 0, NoNewPrivs 1 | PASS |
| `login/admin-password.txt` created (mode 644). Sign-in with it works in the web page and for an API token | PASS |
| Wrong password rejected (web page and `/api-token-auth/` 400) | PASS |
| Made-up data through the API: manufacturers, models, warehouse, asset holder, 6 back office assets, data center, server room, 2 racks, 5 data center assets. Lists, detail pages and the rack view show them | PASS |
| Attachment uploaded in the web page, stored in `data/media`, downloaded with the session and with an API token | PASS |
| Anonymous: `/` and all 400 links collected from the signed-in menus and lists redirect to the sign-in page, `/api/...` 401, the attachment URL redirects to the sign-in page (it was served without a sign-in before the `auth_request` fix) | PASS |
| User without staff status (Mia, added under Users list): the web page refuses the sign-in ("staff account"), the API returns 403 for assets | PASS |
| RQ worker: a job put on `ralph_async_transitions` is processed ("Job OK") | PASS |
| Restart: stop 2 s, healthy after 10 s, password kept | PASS |
| Password line changed, restart: healthy after 11 s, the new password works, the old one is rejected | PASS |
| New Username line (it.lead): created as a second superuser, the other accounts keep their passwords | PASS |
| Invalid login file (password too short): the start stops with the message. With the file fixed it is healthy again after 21 s | PASS |
| No password from the login file or of the added user in the container logs, `logs/`, `data/` or `redis/` | PASS |
| `docker kill` then start: healthy after 11 s. Compose down and up: healthy, 6 + 5 assets and the attachment there | PASS |
| `logs/ralph.log` does not grow while browsing (after the log level change), container stop without error message | PASS |
| Files in `data/`, `logs/` and `secrets/` 600 / 700, login file 644 | PASS |
| Memory about 330 MB (Ralph and worker) + 340 MB (MySQL) + 12 MB (Valkey) + 3 MB (nginx). Images 440 + 212 + 803 + 51 MB (about 500 MB download), database 232 MB | INFO |

## aarch64

Not packaged: `allegro/ralph` and `allegro/ralph-static-nginx` have no arm64 images on Docker Hub (every tag of
20261216.1 is amd64 only).

## Outside services

Watching the containers' TCP connections for 60 seconds while data was added through the API showed only
connections between the containers and from the test client on the LAN. statsd metrics and Sentry
are off (upstream defaults). The pages load nothing from other hosts (checked with the browser on the dashboard,
back office and data center lists, asset detail pages, the rack view and the user list).

## Known limits

- Transitions that create PDF documents (for example handover reports) need upstream's `inkpy` service, which is not
  on Docker Hub and not included.
- Users need the staff status and permissions (or groups) to use the web pages. Only superusers see everything.
- The first start takes about 2 minutes (MySQL setup and about 400 migrations). Later starts take about 10 seconds.
- MySQL needs about 340 MB of memory.
- The login file keeps the last password written to it. After a change in Ralph it is out of date until edited.
