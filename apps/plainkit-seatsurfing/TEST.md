# Seatsurfing 1.147.2 for TOS 7: test report

Package: `plainkit-seatsurfing` (x86_64 and aarch64: `seatsurfing/backend:1.147.2`, `postgres:18.7-alpine3.25` and
`busybox:1.37.0-musl` are published for both on Docker Hub). The application image is the official image of the
Seatsurfing project, unmodified. It contains the Go server and the web UI.

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directory is owned by 1000:1000, then the images are pulled, created and started. The app was opened from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- Four containers: `-secrets` (BusyBox, writes a random database password, a random encryption key and the first
  password of the account `admin@seatsurfing.local`, owner-only, plus `login/admin-password.txt`, mode 644, readable
  with File Manager), `-db` (PostgreSQL 18), Seatsurfing, and `-reset` (same PostgreSQL image, idle unless the
  reset marker exists). All run as `user: 1000:1000`. The Seatsurfing, secrets and reset containers have a read-only
  root filesystem, all capabilities dropped and `no-new-privileges`. Port 8080 is published
  as 18125. The database port is not published.
- Start. The Seatsurfing image is distroless (no shell) and reads the database URL, the encryption key and the
  first password from environment variables. The `-secrets` container copies its static BusyBox binary to the
  `launcher` volume, and the Seatsurfing container starts with `/launcher/busybox sh -c`, waits until the database
  answers on port 5432, reads the three secrets from files into `POSTGRES_URL`, `CRYPT_KEY` and `INIT_ORG_PASS`,
  then `exec`s the original `/app/main`. So no secret is written into the compose file or the container
  configuration. Without the wait, the server stopped with "no such host" when Docker restarted all containers at
  once, and Docker restarted it.
- First run. Seatsurfing creates the organization `Sample Company`, the administrator `admin@seatsurfing.local`
  with the password from `INIT_ORG_PASS`, and an example area `Sample Floor` with 17 spaces (upstream behaviour).
  The generated password starts with `Ss9-`, so it meets the password rules of the web UI (upper and lower case,
  digit, special character).
- Settings: `PUBLIC_SCHEME=http`, `PUBLIC_PORT=18125` (for links in e-mails), `DISABLE_VERSION_CHECK=1` and
  `DISABLE_ANONYMOUS_USAGE_STATS=1`. The gRPC plugin port is not started (no plugins).
- Sign-in from the LAN IP. Seatsurfing looks up the organization by the host name, which answers 404 for an IP
  address. The web UI then falls back to `/auth/singleorg`, which is used when the server has exactly one
  organization, and shows the login form. This is the upstream path for single-organization installs.
- Password reset. If a file named `reset-admin-password` exists in the `login` folder, the `-reset` container waits
  until Seatsurfing is healthy, sets the password of `admin@seatsurfing.local` back to the one in the file with
  bcrypt (`pgcrypto`, the hash format Seatsurfing uses), clears the TOTP secret, the ban and the forced password
  change, enables the account, logs "PlainKit: the password of admin@seatsurfing.local was reset" and deletes the
  marker. It retries for up to 5 minutes while the database is starting.
- Healthchecks: `/app/healthcheck` (upstream) for Seatsurfing, `pg_isready` for the database, the secret files for
  `-secrets`, and "no marker left" for `-reset`.

## Results

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` | check passed (x86_64 and aarch64 packages) |
| Start-up | fresh install healthy after about 10 seconds. `id` is `uid=1000`, `/app` is read-only, the only listening port in the container is 8080 |
| Sign-in | from the LAN IP: `admin@seatsurfing.local` with the password file opens the booking page (screenshot 01). A wrong password is refused (the API answers 400, upstream) |
| Areas and floor plan | an area `Ground Floor` added in Administration > Areas with an uploaded floor plan (1200x700 PNG): stored in the database and shown on the booking page |
| Bookings | as administrator: Desk 3 "Sprint planning" and Conference 1 "Team meeting" booked on the map, both shown in My bookings (screenshot 03) and on the dashboard (screenshot 02) |
| Second user | `anna@example.com` added in Administration > Users (screenshot 04). At her first sign-in the UI asks for a new password (upstream), then she booked Desk 7, which shows as "Already booked" for the administrator (screenshot 01) |
| Anonymous access | `/user/me`, `/user/`, `/booking/`, `/location/`, `/setting/` and `/stats/` answer 401. `/auth/singleorg` shows only the organization name |
| Password change | changed in Preferences > Security and through the API: after a restart the new password signs in and the old one is refused |
| Container restart | `docker compose restart`: Seatsurfing waits for the database and starts without errors (no restarts by Docker) |
| Password reset | `login/reset-admin-password` created, restart: the log shows "PlainKit: the password of admin@seatsurfing.local was reset", the marker is deleted, the file password signs in and the changed one is refused |
| Uninstall + reinstall (data kept) | healthy again, organization, users, areas, floor plans, bookings and password unchanged |
| Memory | about 39 MB for Seatsurfing and 33 MB for PostgreSQL at rest. Image size: about 68 MB for `seatsurfing/backend` |
| Logs | Seatsurfing logs the upstream warning "No valid JWT_PRIVATE_KEY" and generates a key at each start. Access tokens are signed with it, refresh tokens are stored in the database, so after a restart the web UI gets a new access token and users stay signed in (checked). No other warnings or errors |
| Outbound requests | server: none (version check and usage statistics turned off), and mail servers once mail is set up. Browser: none on the pages checked (login, booking map, My bookings, preferences, administration pages) |

## Notes for users and reviewers

- The description (`important`) explains the sign-in with the password file (which keeps only the first
  password), the example organization and floor plan, the default time zone (Europe/Berlin) and where to change it,
  the new password at the first sign-in of added users, adding the NAS address as primary domain for links in
  e-mails, the copy buttons that need HTTPS, the turned-off version check and statistics, the password reset
  marker, and backing up the app folder (the encryption key in `secrets` is needed with the database).
- The administration dashboard shows a banner for the hosted version of Seatsurfing (upstream). The UI offers to set
  up a second factor after sign-in (upstream, can be skipped with "Maybe later").
- Name: the package says it is not affiliated with or endorsed by the Seatsurfing project (description, `auth`), and
  uses its own icon instead of the Seatsurfing logo.
- Data: `DockerAppData/plainkit-seatsurfing` (`db`, `secrets`, `login`, `launcher`).
- License: GPL-3.0 (`LICENSE`, GNU General Public License version 3).
- Icon: drawn for this package (a desk with a location pin), 7 elements, 0.7 KB.
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues
