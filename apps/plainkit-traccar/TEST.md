# Traccar 6.18.1 for TOS 7: test report

Package: `plainkit-traccar` (x86_64 and aarch64: `traccar/traccar:6.18.1-debian`, `postgres:18.7-alpine3.25` and
`busybox:1.37.0-musl` are published for both on Docker Hub). The application image is the official image of the
Traccar project, unmodified. It contains the tracking server and the web interface.

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directory is owned by 1000:1000, then the images are pulled, created and started. The app was opened from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- Four containers: `-secrets` (BusyBox, writes a random database password and the first password of the account
  `admin`, owner-only, plus `login/admin-password.txt`, mode 644, readable with File Manager), `-db` (PostgreSQL 18),
  `-reset` (PostgreSQL client image, idle unless the reset marker exists) and Traccar. All run as `user: 1000:1000`;
  Traccar, `-secrets` and `-reset` also with a read-only root filesystem, all capabilities dropped and
  `no-new-privileges`. Port 8082 (web) is published as 18127, and five device ports as 15055 (OsmAnd / Traccar
  Client), 15023 (GT06), 15027 (Teltonika), 15013 (H02) and 15093 (Watch). The other protocol ports listen only
  inside the container.
- Settings come from environment variables (`CONFIG_USE_ENVIRONMENT_VARIABLES=true`): PostgreSQL with the password
  read from the secrets folder at start (not written into the compose file), console logging (the log folder is a
  tmpfs), media files and the web override folder in `data`, Java heap up to 512 MB. Traccar ignores an empty
  environment variable, so the daily usage statistics to `traccar.org/analytics` are turned off with
  `server.statistics` set empty in a small configuration file the start script writes to `/tmp`.
- First account. Traccar makes the first account that registers an administrator, and new installs allow
  self-registration. To leave no window for anyone else, on the first start Traccar is started with its web server on
  `127.0.0.1` only, the start script creates `admin` through the API with the password from the secrets folder, signs
  in, sets `registration` to false in the server settings, stops Traccar, writes the marker `data/.plainkit-admin-created`
  and then starts Traccar normally. The healthcheck requires that marker.
- Password reset. If a file named `reset-admin-password` exists in the `login` folder, the `-reset` container sets the
  password of `admin` back to the one in the file in the database (PBKDF2-HMAC-SHA1, 1000 iterations, 24-byte salt and
  hash in hex, the older format Traccar still verifies, computed with pgcrypto in a temporary PL/pgSQL function),
  clears its one-time-password key and enables the account, logs "PlainKit: the password of admin was reset" and
  deletes the marker. It retries for up to five minutes while the database starts.
- Healthchecks: `GET /api/server` answers 200 and the first-start marker exists (bash `/dev/tcp`, the image has no
  curl), `pg_isready` for the database, the secret files for `-secrets`, and "no marker left" for `-reset`.

## Results

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` | check passed (x86_64 and aarch64 packages) |
| Start-up | fresh install healthy after about 15 seconds. Log: database schema created by Liquibase, "PlainKit: account admin created, self-registration turned off". `id` is `uid=1000` |
| Sign-in | from the LAN IP: `admin` with the password file opens the map. A wrong password is refused (401) |
| Anonymous access | `/api/devices` answers 401. Registering a new account without signing in is refused ("Registration disabled"), the server settings show `registration: false` |
| Devices and positions | three devices added (van, motorbike, car). Positions sent over HTTP to port 15055 in the OsmAnd format (the protocol of Traccar Client) arrive: devices turn Online, positions, battery level, distance and motion are stored. The device ports 5055, 5023, 5027, 5013 and 5093 listen in the container |
| Map | live map with the devices, the device card with speed, distance and fix time (screenshot 01). Show Address returns the street (the address lookup runs only on request) |
| Route replay and reports | replay of the day's route of a device (screenshot 02), summary report for all devices, speed chart (screenshot 03), geofence created |
| Second user | `somchai` added by the admin (screenshot 04) with one device assigned. He signs in and sees only that device. Reading another device or its positions is refused ("Device access denied"), changing the server settings and making himself administrator are refused (400) |
| Password change | the admin password changed through the account API: the new one signs in, the file password is refused |
| Password reset | `login/reset-admin-password` created and all containers restarted at once: the reset waits for the database, the log shows "PlainKit: the password of admin was reset", the marker is deleted, the file password signs in and the changed one is refused |
| Uninstall + reinstall (data kept) | healthy again after about 10 seconds, the devices, 81 positions and the geofence unchanged, the first-start step is not repeated |
| Memory | about 320 MB for Traccar (Java) and 60 MB for PostgreSQL at rest, under 1 MB each for the other two. Image size: about 351 MB for `traccar/traccar`, 316 MB for `postgres` |
| Logs | no warnings or errors from Traccar (Java prints its standard notice about `sun.misc.Unsafe` used by Guice at start) |
| Outbound requests | server: none at rest with statistics off. Show Address sends the coordinates to LocationIQ (Traccar's default address service), and mail, SMS or webhooks once notifications are set up. Browser: the map tiles, fonts and style from `tiles.openfreemap.org`, and a flag icon from `cdn.jsdelivr.net` on the login page (upstream web interface). Both are described in the app description |

## Notes for users

- Traccar Client and OsmAnd send to `http://NAS-IP:15055`. Hardware trackers are set (usually by SMS) to the NAS IP and
  the port of their protocol. For trackers away from home, the port has to be forwarded on the router.
- The web interface runs over plain HTTP on the home network. Put it behind HTTPS before opening it to the internet.
