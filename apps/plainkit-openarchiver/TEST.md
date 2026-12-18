# Open Archiver 0.7.0 for TOS 7: test report

Package: `plainkit-openarchiver` (`logiclabshq/open-archiver:v0.7.0`, the official Open Archiver image published by
the project on Docker Hub for amd64 and arm64, plus `postgres:17.12-alpine3.25`, `valkey/valkey:9.2.2-alpine3.25`,
`getmeili/meilisearch:v1.38.2` (the version upstream's compose file uses), `nginxinc/nginx-unprivileged:1.31.7-alpine3.24`
and `alpine:3.25.0` for the secrets). All images are used unmodified (Open Archiver: AGPL-3.0).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the images are pulled, created and started. Open Archiver was used
from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. The test mailbox
was an Mbox file written for this test (10 messages between invented people at `.test` domains, one with a text
attachment).

## Packaging notes

- All services run as `1000:1000`. The app, Valkey, Meilisearch, nginx and secrets services drop all
  capabilities and set `no-new-privileges`; Meilisearch, nginx and secrets also have read-only root file systems.
  The app image's own entrypoint (database migrations, then `pnpm docker-start:oss`) is kept; it runs the API, the
  web interface and the ingestion, indexing and sync workers.
- Secrets: the `secrets` service generates the PostgreSQL and Valkey passwords, the Meilisearch master key, the
  JWT secret and `ENCRYPTION_KEY` (encrypts stored mailbox credentials) on first start, mode 600. They are
  exported before the app starts. `umask 077` makes the archived `.eml` files 600.
- First account: upstream asks the first visitor to create the admin account (`/setup`), so whoever opens the page
  first would own the archive. On first start a background step (double fork) waits for `/v1/auth/status`, and
  while `needsSetup` is true it creates `admin@openarchiver.local` with a random password through
  `/v1/auth/setup` and writes it to `login/admin-password.txt` (mode 644). It does nothing once the file exists or
  setup is done.
- Plain HTTP on any address: no `ORIGIN` or `APP_URL` is set. Without `ORIGIN`, the SvelteKit server assumes https,
  so its own cross-site form check refused every upload and form post made over http (403 "Cross-site POST form
  submissions are forbidden"). The nginx service in front sets `X-Forwarded-Proto` (`PROTOCOL_HEADER`) and keeps
  the Host header, so the origin matches whatever NAS address the browser uses. nginx also has larger proxy buffers
  (SvelteKit sends long `Link` headers, which gave 502 with the defaults) and allows 100 MB uploads, the same as
  `BODY_SIZE_LIMIT`.
- Not included: Apache Tika (the built-in extractor reads PDF, Office and text attachments up to 50 MB), the SMTP
  journaling port, and `APP_URL` for Google Workspace / Microsoft 365 OAuth, which needs a public address
  registered with the provider. `ENABLE_DELETION=false` (upstream default): archived emails cannot be deleted.
  Sync interval 5 minutes instead of 1. Meilisearch analytics off.

## Results (x86_64)

| Test | Result |
|---|---|
| Fresh install: all six services healthy after about 10 s (the app needs about a minute for its first migrations on slower hardware), app processes uid 1000 (`node`), CapEff 0, NoNewPrivs 1, no zombie processes | PASS |
| `login/admin-password.txt` created (admin@openarchiver.local, random 29-character password, mode 644). `/v1/auth/status` answers `needsSetup: false`, a second `setup` call is refused (403), a wrong password 401 | PASS |
| Secrets mode 600, archived `.eml` files 600, storage folder 700 | PASS |
| Anonymous: ingestion sources, search, users and dashboard stats all 401. Only the public system settings (language, theme) answer | PASS |
| Browser from the LAN IP over http: sign-in, dashboard, Ingestion Sources > Create New > Mbox Import with a file upload, archived email list, single email view with integrity report, search | PASS |
| Import: the 10 messages were archived and indexed within seconds, search for "pallets" finds them, "shipping delay" 2 results, the attachment text ("1280") is found | PASS |
| Same through the API with a token: upload (multipart) and `mbox_import` source, imported and searchable | PASS |
| Restart of all services: healthy after about 8 s, data, search and login kept | PASS |
| `docker kill` of the app then start: healthy, data kept | PASS |
| Uninstall and reinstall with data kept: healthy, admin login, 20 archived emails and search results kept, the account step does not run again | PASS |
| Memory with the test data: app about 750 MB (API, web and three workers), Meilisearch about 180 MB, PostgreSQL 45 MB, Valkey 13 MB, nginx 3 MB | PASS |

## aarch64

The arm64 images (`docker image inspect` reports arm64 for all six) were installed the same way under QEMU
user-mode emulation (binfmt). Meilisearch (v1.38.2 and also v1.60.1) stops at its first start under QEMU with
"Function not implemented (os error 38)", a system call the emulator does not provide. So the stack was run once
more with every service arm64 except Meilisearch (native x86_64): all healthy, `uname -m` aarch64 in the app,
database, Valkey and nginx containers, app uid 1000, the account step wrote the password file, anonymous API calls
401, login works, an Mbox upload was imported (10 messages) and found by search. The aarch64 package will be
submitted once Meilisearch on arm64 has been confirmed on real hardware.

## Outside services

No telemetry; Meilisearch analytics are off. Open Archiver connects only to the mail servers and accounts added as
sources. The web server asks api.github.com for the latest release at most once an hour while pages are opened
(update notice). SSO is used only after it is set up.

## Notes for users

- Sign in as admin@openarchiver.local with the password from `login/admin-password.txt`. Change it under
  Settings > Account. The file keeps the first password.
- Add mail on the Ingestion Sources page (Archive menu) > Create New: IMAP or JMAP accounts, or PST, EML and Mbox
  files of up to 100 MB per upload.
