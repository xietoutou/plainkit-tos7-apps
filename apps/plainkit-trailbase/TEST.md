# TrailBase 0.37.5 for TOS 7: test report

Package: `plainkit-trailbase` (x86_64 and aarch64). Image: `trailbase/trailbase:0.37.5` (the upstream project's
official multi-arch image on Docker Hub, unmodified, Alpine based).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directory is owned by 1000:1000, then the image is pulled, created and started. The app was opened from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS
(`window.isSecureContext` is false there, and every step below still works).

## Packaging notes

- One container, `user: 1000:1000` (the image's own `trailbase` user), read-only root filesystem, all capabilities
  dropped, `no-new-privileges`, `/tmp` as tmpfs. Port 4000 in the container is published as 18117.
- Data: `depot` -> `/app/traildepot` (the SQLite databases `main.db`, `logs.db`, `session.db`,
  `config.textproto`, migrations, uploaded files, backups and the token signing keys) and `login` -> `/login`.
- First start. Upstream creates an admin account `admin@localhost` with a random password that is printed only in
  the container log. The entrypoint wrapper (a shell script in docker-compose.yml) instead:
  1. writes a random password to `login/admin-password.txt` (mode 644, readable with File Manager) if the file
     does not exist;
  2. starts the server once on 127.0.0.1:4999, with its log in the tmpfs, until it logs "Listening on" (this
     creates the depot, runs the migrations and creates the default admin), then stops it;
  3. with the upstream CLI renames the admin to `admin@example.com` (`trail user change-email`) and sets the
     password from the file (`trail user change-password`). `trail user add` fails in 0.37.5 with
     "Internal(Error { code: Unknown, extended_code: 1 })", so the default admin is reused;
  4. adds `disable_password_auth: true` to the `auth` block of `config.textproto` (upstream: "Disables
     password-based sign-up. Does not affect already registered users");
  5. writes the marker `depot/.plainkit-setup-done`.
  On every start it sets the private key files in `depot/secrets` to mode 600, then execs
  `trail --depot /app/traildepot run --address 0.0.0.0:4000`.
- Healthcheck: `wget` of `/api/healthcheck` (answers "Ok").
- E-mail: upstream default (no SMTP host, falls back to a local sendmail that does not exist in the image). The
  description says to tick Verified when adding users and to set SMTP under Settings > Email for mails.
- Image size 135 MB. Memory after the tests: about 97 MB.

## Results

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` (both architectures) | check passed |
| Start-up | healthy 10 seconds after start; log line "plainkit: admin account admin@example.com ready, open sign-up turned off"; `id` is `uid=1000(trailbase)`; `touch /app/x` and `/etc/x` fail (read-only). Only port 4000 listens (plus Docker's internal DNS on 127.0.0.11) |
| Sign-up | `POST /api/auth/v1/register` answers 403 |
| Sign-in | admin console at `/_/admin/` from the LAN IP: wrong password refused (401), `admin@example.com` with the password file opens the dashboard (screenshots 01, 02); the session survives a page reload |
| Tables and SQL | SQL editor: `CREATE TABLE plants (...) STRICT` (the console asks to confirm a schema change without a migration, Proceed), `INSERT ... RETURNING` of 3 rows; table view shows the rows (screenshot 03); a `GROUP BY` query (screenshot 04) |
| Record API | table `plants` > API > Add API "plants", ACL World: Read, Authenticated: Create, Read, Update, Delete (screenshot 05), saved to `config.textproto`. `GET /api/records/v1/plants` anonymously lists the rows, filter `?filter[room]=kitchen` works; anonymous POST and DELETE answer 403; with the admin token POST answers `{"ids":["4"]}` and PATCH updates `water_every_days` |
| Users | Accounts > Add `anan@example.com` with Verified: signs in through `/api/auth/v1/login` (200), creates a record (200), `/api/_admin/tables` answers 403, the admin console shows "NOT AN ADMIN". `mali@example.com` added without Verified cannot sign in (401) (screenshot 06 shows both) |
| Not exposed | `/api/_admin/config` without a token 401, `/config.textproto`, `/secrets/keys/private_key.pem`, `/traildepot/...` 401 |
| Uninstall + reinstall (data kept) | healthy again after 10 seconds, the first-start step does not run again (no "plainkit:" log line), table rows, the API, `anan` and the admin password are unchanged, sign-up still 403, `private_key.pem` is mode 600 |
| Logs | start-up messages and "Falling back to local sendmail: Missing: SMTP host" only |
| Outbound requests | none from the browser while opening every admin page (tables, SQL editor, ERD, accounts, WASM, logs, API explorer, settings) |

## Notes for users and reviewers

- The description (`important`) explains the sign-in with `admin@example.com` and the password file (which keeps
  only the first password), that open sign-up is off, adding people with Verified, that non-admin accounts use
  the APIs but not the console, how to publish a table as an API with its access rules and the API URL, SMTP
  under Settings > Email, and backing up the `depot` folder.
- There is no end-user sign-in page in this version (`/_/auth/*` is a separate optional WASM component). Apps
  sign their users in through the API.
- Data: `DockerAppData/plainkit-trailbase` (`depot`, `login`).
- License: OSL-3.0 (`LICENSE`, OSI approved).
- Icon: the upstream `assets/favicon.svg` with only the Inkscape editor metadata removed (14 elements, 4.3 KB).
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues
