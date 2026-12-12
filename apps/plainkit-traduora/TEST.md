# Traduora 0.23.0 for TOS 7: test report

Package: `plainkit-traduora` (x86_64 only: the upstream image `traduora/traduora:v0.23.0` on Docker Hub is
published for amd64 only). The image is the upstream project's official image, unmodified (Alpine, Node.js).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directory is owned by 1000:1000, then the image is pulled, created and started. The app was opened from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS
(`window.isSecureContext` is false there, and every step below still works).

## Packaging notes

- One container, `user: 1000:1000` (the image's `node` user), read-only root filesystem, all capabilities dropped,
  `no-new-privileges`, `/tmp` as tmpfs. Port 8080 in the container is published as 18118.
- Database: the upstream SQLite option (`TR_DB_TYPE=better-sqlite3`, `TR_DB_DATABASE=/data/traduora.sqlite3`), so
  no separate database container is needed. Migrations run automatically on start.
- Secrets. 0.22.0 made `TR_SECRET` mandatory in production and 0.23.0 creates the default admin only when
  `TR_ADMIN_PASSWORD` is set (security advisories GHSA-w5wm-pf8g-hmgc and GHSA-vjr4-28gx-35p8). The entrypoint
  wrapper writes, on the first start only, a random 32-byte hex secret to `data/.tr_secret` (umask 077, mode 600)
  and a random admin password to `login/admin-password.txt` (mode 644, readable with File Manager), exports both
  and execs the image's `node src/main.js`. The seed then creates `admin@example.com`
  (`TR_ADMIN_EMAIL`, `TR_ADMIN_NAME=Admin`). On later starts the seed does not touch an existing account.
- `TR_SIGNUPS_ENABLED=false`: open sign-up is off. Invited people can still sign up with the token from their
  invitation link (upstream behaviour).
- `TR_THROTTLE_TTL=60000`, `TR_THROTTLE_LIMIT=1200`. In v0.23.0 the global rate limit defaults to ttl 0 / limit 0,
  and with those defaults every request, including `/health`, was answered with 429 "Too Many Requests". The
  login rate limit (`TR_AUTH_THROTTLE_*`) and the failed-login lockout keep their upstream defaults.
- `NODE_OPTIONS=--max-old-space-size=1024` instead of the image's 12288 (NAS memory).
- `TR_VIRTUAL_HOST=http://localhost:18118`: upstream uses it to build links (invitations, e-mails). The NAS address
  is not known in advance, so the description tells the admin to replace localhost with the NAS IP in the
  invitation link.
- Healthcheck: `wget` of `/health`.
- Image size 589 MB. Memory after the tests: about 90 MB.

## Results

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` | check passed |
| Start-up | healthy 10 seconds after start; log "Default admin user created successfully: admin@example.com"; `id` is `uid=1000(node)`; `touch /opt/traduora/x` and `/etc/x` fail (read-only). Only port 8080 listens (plus Docker's internal DNS on 127.0.0.11) |
| Sign-up | `POST /api/v1/auth/signup` for a new e-mail answers 404 |
| Sign-in | from the LAN IP: wrong password "Bad credentials."; `admin@example.com` with the password file opens the project list; the session survives a page reload (screenshot 01) |
| Projects and terms | project "Garden app" created; a term added in Terms > New Term; Import of a flat JSON file to `en_US`: "Terms Added 6, Skipped 1, Translations Upserted 7" (screenshot 04) |
| Translating | locale `th_TH` added; 5 Thai translations typed in the editor and saved with the check button (screenshot 03, locales with progress in screenshot 02) |
| Export | Export page, Thai, Android Resources (XML): the browser downloads `th_TH.xml` with the Thai strings (screenshot 06); the API returns the same data as flat JSON and Gettext |
| Team | Team > Add team member `somchai@example.com` (Viewer) shows the invitation link with a Copy button (screenshot 05). A new invitation link for `nok@example.com`, opened with the LAN IP instead of localhost, shows "Create an account"; Nok signs up and sees the project as Viewer. `anan@example.com` signed up with an invitation token through the API |
| Roles | Viewer: reads terms, editing a translation and deleting the project answer 404. Editor: editing a translation 200, deleting the project and inviting answer 404. Anonymous `/api/v1/projects` 401 |
| API keys | API Keys > Add API client "CI build" (Viewer) shows client ID and secret once; `client_credentials` token exports Thai as Gettext; deleting the project with it answers 401 |
| Password change | admin password changed through the API; after reinstall the new password works and the one in the file does not (the seed does not reset it) |
| Not exposed | `/data/traduora.sqlite3`, `/.env`, `/data/.tr_secret`, `/login/admin-password.txt`, `/../data/...` all return the web app's index.html (SPA fallback), not files. `/api/v1/swagger` is the upstream API documentation |
| Uninstall + reinstall (data kept) | healthy again after 10 seconds; project, locales, translations, members, API client and the changed admin password are unchanged. An unplanned restart of the Docker host during the test also kept everything |
| Logs | access log plus upstream warnings: "Redis configuration is missing" (optional, in-memory login-attempt storage is used), Nest "setBasePath is deprecated", "No email transport configured", "Google Auth is disabled" |
| Outbound requests | from the browser: `fonts.googleapis.com` and `fonts.gstatic.com` (the upstream web app loads its font from Google Fonts; without internet it falls back to a system font) |

## Notes for users and reviewers

- The description (`important`) explains the sign-in with `admin@example.com` and the password file (which keeps
  only the first password), that open sign-up is off, inviting people with the link from Team > Add team member
  (replace localhost with the NAS IP), that no e-mail is sent, API keys for build scripts, and backing up `data`.
- Trademark: Ever® Traduora™ is a trademark of Ever Co. LTD. The package uses the name only to identify the
  software, says it is not affiliated with or endorsed by Ever Co. LTD (description, `auth`, README), and uses its
  own icon instead of the Traduora logo.
- Data: `DockerAppData/plainkit-traduora` (`data`, `login`).
- License: AGPL-3.0 (`LICENSE`).
- Icon: drawn for this package (two speech bubbles with "A" and "文"), 5 elements, 0.7 KB.
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues
