# Reitti 5.13.4 for TOS 7: test report

Package: `plainkit-reitti` (x86_64 and aarch64). Images, all multi-arch on Docker Hub:
- `dedicatedcode/reitti:5.13.4` and `dedicatedcode/reitti-tile-cache:5.13.4` (the upstream project's official
  images, unmodified);
- `imresamu/postgis:17-3.5.4-alpine3.23`: the official `postgis/postgis` image is amd64 only, and upstream's
  README tells ARM users to use this multi-arch build of it (by a docker-postgis maintainer); it is used for
  both architectures so the package is the same everywhere;
- `redis:8.12.2` (Docker official image);
- `alpine:3.25.0`.

Environment: Ubuntu 22.04, Docker 24.0.7 / Compose v2. The install was simulated the way the App Center does it:
the data directory is owned by 1000:1000, then the images are pulled, created and started. The site was opened
from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- Upstream's compose file uses the fixed database password `reitti`. Here `plainkit-reitti-secrets` (alpine,
  read-only root, all capabilities dropped) creates `secrets/db_password` (mode 600) on first start; PostGIS reads
  it with `POSTGRES_PASSWORD_FILE`, and Reitti's entrypoint is wrapped in one `sh` line that exports it as
  `POSTGIS_PASSWORD` (Reitti reads it only from the environment), then runs the image's own `/entrypoint.sh`.
- Reitti's image starts as root and switches user with `su-exec`; its entrypoint has a documented branch for
  running as a normal user, which this package uses (`user: 1000:1000`; the log says "Container is running as
  UID 1000, not root").
- The tile cache is upstream's nginx image, which runs as root on port 80. Its own config template is rendered
  to `/tmp/nginx.conf` with port 8080, the pid file in `/tmp`, errors on the console and the access log off; the
  cache folder `/var/cache/nginx` is in the app data. Reitti is pointed at it with
  `TILES_CACHE=http://plainkit-reitti-tiles:8080`. Without it, map tiles return 404 (seen in testing).
- No default admin password: upstream clears it, and the first visit opens a setup page where the admin password
  is set. The description tells users to do this right after installing.
- All five containers run as uid 1000 (`id -u` in each); all data files are owned by 1000.
- Healthchecks: Reitti `GET /actuator/health` (curl, as upstream); tile cache `GET /health`; PostGIS
  `pg_isready`; Redis `redis-cli ping`; secrets: password file present.
- Memory after the tests: Reitti about 890 MB (Java), PostGIS 45 MB, tile cache 38 MB, Redis 13 MB.

## Results

Test data: a generated GPX track of one day in Bangkok (775 points: home, office, park, office, home).

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` (both architectures) | check passed |
| Start-up | all five containers healthy in about 35 seconds |
| First visit | redirects to `/setup`; the admin password was set there (screenshot 01) and the admin logged in |
| GPX import | Settings > Import Data: "Successfully processed 1 file(s) with 775 location points" (screenshot 02); the background job finished in about 1 second |
| Timeline and map | the day shows 5 stays and 4 trips with times, distances and travel modes, place names from the geocoder, and the route on the map; 76 map tile requests through the tile cache all returned 200 (screenshot 03) |
| Live tracking API | `POST /api/v1/ingest/owntracks` with the default API token returned 200; the same request with a wrong token returned 401; the token usage is listed under Settings > API Tokens (screenshot 04) |
| Uninstall + reinstall (data kept) | the setup page does not come back, the admin logs in with the same password, and the imported day is unchanged (screenshot 05) |

## Notes for users and reviewers

- The description (`important`) explains:
  - setting the admin password on the setup page right after installing;
  - connecting OwnTracks, GPSLogger or Overland with the API token, and that the phone must reach
    `http://NAS-IP:18103`; importing older data;
  - privacy: place names come from the public OpenStreetMap Nominatim service and map tiles from upstream's
    tile server, so stop coordinates and viewed map areas are sent there (geocoding can be changed);
  - memory use of about 1 GB.
- Data: `DockerAppData/plainkit-reitti` (`db`, `data`, `redis`, `tiles`, `secrets`).
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## Package revision 5.13.4.1

Redis is started with `--ignore-warnings ARM64-COW-BUG`. On arm64 it tests the kernel for an old copy-on-write
bug at start and exits when the test fails, which stops the app (seen in the aarch64 review of another
PlainKit package). Test with the Redis image as uid 1000, read-only, under QEMU for arm64: without the option it
exits with code 1 at start, with it it runs and accepts connections. On amd64 the option changes nothing.
Nothing else in the package changed.
