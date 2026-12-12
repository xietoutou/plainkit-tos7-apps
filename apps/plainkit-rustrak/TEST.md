# Rustrak 0.39.0 for TOS 7: test report

Package: `plainkit-rustrak` (x86_64 and aarch64: `rustrak/rustrak-server:v0.39.0`, `php:8.4.28-cli-alpine3.25` and
`busybox:1.37.0-musl` are published for both on Docker Hub). The application image is the official image of the
Rustrak project, unmodified. It contains the server and the web dashboard and uses SQLite.

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directory is owned by 1000:1000, then the images are pulled, created and started. The app was opened from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- Three containers: `-secrets` (BusyBox, writes a random session key and the first password of the account
  `admin@rustrak.local`, owner-only, plus `login/admin-password.txt`, mode 644, readable with File Manager, and
  `config/public-url.txt`), `-reset` (PHP CLI, idle unless the reset marker exists) and Rustrak. All run as
  `user: 1000:1000` with a read-only root filesystem, all capabilities dropped and `no-new-privileges`. Port 8080 is
  published as 18126.
- Start. The Rustrak image is distroless (no shell) and reads its settings from environment variables. The
  `-secrets` container copies its static BusyBox binary to the `launcher` volume, and the Rustrak container starts
  with `/launcher/busybox sh -c`, reads the session key into `SESSION_SECRET_KEY`, and only on the first start (no
  database yet) the first account into `CREATE_SUPERUSER`, then `exec`s the original `/app/rustrak`. No secret is
  written into the compose file or the container configuration. Passing `CREATE_SUPERUSER` only before the database
  exists avoids the upstream warning "users already exist" at every start.
- First run. Rustrak creates `admin@rustrak.local` as owner. There is no sign-up page: other people join only through
  an invitation from an owner or a member with the permission.
- DSN address. Rustrak puts `PUBLIC_URL` into the DSN of each project, and without it the bind address
  (`http://0.0.0.0:8080`), which no SDK can reach. The package reads `PUBLIC_URL` from `config/public-url.txt`
  (first line, only accepted if it is an `http://` or `https://` address with host and optional port). The file
  starts as `http://NAS-IP:18126`, so the DSN shows the right port and a visible placeholder, and the description
  tells users to put the address of their NAS there. The web interface itself works from any address (cookies and
  links are relative, invitation links are built from the browser's address).
- Settings: `RUSTRAK_TELEMETRY=off`, `DO_NOT_TRACK=1`, `RUSTRAK_METRICS=off` (the unauthenticated `/metrics` stays
  off). The session cookie is not `Secure` unless `SSL_PROXY` is set (upstream default), so sign-in works over plain
  HTTP.
- Password reset. If a file named `reset-admin-password` exists in the `login` folder, the `-reset` container (which
  Rustrak waits for at start) sets the password of `admin@rustrak.local` back to the one in the file with Argon2id
  (PHP `password_hash`, the PHC format Rustrak verifies), deletes its two-factor enrolment and recovery codes, logs
  "PlainKit: the password of admin@rustrak.local was reset" and deletes the marker. Rustrak has no command or
  admin function to set another user's password, so this is done in the database.
- Healthchecks: `/app/rustrak healthcheck` (upstream) for Rustrak, the secret files for `-secrets`, and "no marker
  left" for `-reset`.

## Results

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` | check passed (x86_64 and aarch64 packages) |
| Start-up | fresh install healthy after about 10 seconds. Log: "Superuser created: admin@rustrak.local", "Telemetry is off". `id` is `uid=1000`, writing to `/app` fails (read-only). The only listening port in the container is 8080 |
| Sign-in | from the LAN IP: `admin@rustrak.local` with the password file opens the dashboard. A wrong password is refused (401) |
| Anonymous access | `/api/projects` and the other API routes answer 401. Sending an event with a wrong DSN key answers 401 |
| Project and DSN | project "Shop Backend" created: with `config/public-url.txt` changed to the test host and a restart, the DSN on the SDK page shows that address (screenshot 04) |
| Events | four events sent with `curl` to the store endpoint and errors sent with the official Python SDK (`sentry-sdk` 3.1.0) from another container: all arrive grouped into issues with stack trace, source lines, release and environment (screenshots 01 to 03) |
| Issue handling | issues resolved from the issue page (two by the owner, one by the second user below): they leave the Open list, 3 open issues remain (screenshot 01). Over plain HTTP the copy buttons use the `execCommand` fallback of the dashboard (`shared/lib/clipboard.ts`) |
| Second user | a role "Developer" (view and edit issues) created in Settings > Roles, `max@example.com` invited in Settings > Members, the invitation accepted with a new password on the invite page, then added to the project with that role. Max sees and resolves the project's issues, while deleting the project, listing the team and creating a project answer 403 |
| Password change | changed in Settings > Profile: after a restart the new password signs in and the file password is refused |
| Password reset | two-factor sign-in turned on for the owner (a password login then asks for a code), then `login/reset-admin-password` created and the app restarted: the log shows "PlainKit: the password of admin@rustrak.local was reset", the marker is deleted, the file password signs in without a two-factor code and the changed one is refused |
| Uninstall + reinstall (data kept) | healthy again after about 10 seconds, the project, its issues and events and the password unchanged (screenshots taken after the reinstall), no warning in the log |
| Memory | about 84 MB for Rustrak at rest (the reset and secrets containers use about 1 MB each). Image size: about 88 MB for `rustrak/rustrak-server` |
| Logs | no warnings or errors |
| Outbound requests | server: none with telemetry off, and mail servers or webhooks once alerts are set up, the sites added to uptime checks, and the plugin index on GitHub when the Plugins page is used (upstream). Browser: the dashboard asks `https://rustrak.dev/versions.json` for the latest version (built into the upstream bundle, it cannot be turned off at run time, described in the app description). Nothing else on the pages checked |

## Notes for users and reviewers

- The description (`important`) explains the sign-in with the password file (which keeps only the first
  password), where to copy the DSN, setting the NAS address in `config/public-url.txt`, adding colleagues (role,
  invitation, project membership), e-mail for invitations, the telemetry that is off and the version check of the
  browser, the password reset marker, and backing up the app folder.
- Name: the package says it is not affiliated with or endorsed by the Rustrak project (description, `auth`), and
  uses its own icon instead of the Rustrak logo.
- Data: `DockerAppData/plainkit-rustrak` (`data`, `secrets`, `login`, `config`, `launcher`).
- License: AGPL-3.0-only (`LICENSE`, `LICENSING.md`: the server and dashboard are AGPL-3.0-only, only the client
  package is MIT).
- Icon: drawn for this package (a bug with a pulse line), 5 elements, 0.6 KB.
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues
