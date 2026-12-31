# farmOS 3.5.13 for TOS 7: test report

Package: `plainkit-farmos` (x86_64 and aarch64). Images: `farmos/farmos:3.5.13` (the upstream project's official
multi-arch image on Docker Hub, unmodified), `postgres:16.16-alpine3.25` and `alpine:3.25.0` (Docker official
images).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it:
the data directory is owned by 1000:1000, then the images are pulled, created and started. The app was opened from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- Three containers, all `user: 1000:1000`; the secrets and app containers have a read-only root filesystem, all
  capabilities dropped and `no-new-privileges`:
  - `plainkit-farmos-secrets` (alpine): on the first start writes the database password to `secrets/db_password`
    and a random administrator password to `login/admin-password.txt` (both mode 600, folders `secrets` and `login`
    mode 700, owner uid 1000, readable with File Manager as the NAS administrator). Then it idles.
  - `plainkit-farmos-db` (postgres): `POSTGRES_PASSWORD_FILE` from `secrets/`.
  - `plainkit-farmos`: Apache + PHP 8.3 as uid 1000. A non-root Apache cannot listen on port 80, so the wrapper
    copies `/etc/apache2` to `/tmp` and changes `Listen 80` and the virtual host to 8080 (same method as the
    official WordPress image packages); PHP upload limit 128 MB. `/tmp` and `/var/run/apache2` are tmpfs. The
    farmOS code stays in the read-only image; only these folders are volumes: `web/sites` (filled from the image's
    `/var/farmOS/web/sites` on the first start, as the upstream entrypoint does for an empty folder), `private`
    (private file system: photos and files attached to records), `keys` (OAuth2 key pair for the API).
    Healthcheck: `curl` on `http://127.0.0.1:8080/user/login`, only after the wrapper has started Apache.
- Start-up page (since 3.5.13.2). The first start installs farmOS before Apache can start, which took 25 seconds to
  a few minutes depending on the CPU. Meanwhile PHP's built-in server (from the same image) answers on port 8080 with
  a static "farmOS is starting" page that reloads every 10 seconds, so the address opens right after installation
  instead of refusing the connection. The wrapper stops it before Apache starts; it serves only that page.
- Install without the web installer. Upstream asks the owner to open `/core/install.php` and fill in the database
  and the first account; on a NAS anybody on the network could do it first. The wrapper waits for PostgreSQL, puts
  the private file path (`/opt/drupal/private`) and the config sync folder into `settings.php` (upstream requires
  a private file path) and runs `drush site:install farm` with the database URL and `admin` / the generated
  password. Upstream's install also generates the OAuth2 keys in `/opt/drupal/keys` (outside the web root); this
  is why that folder is a volume (on a read-only image the install logged `mkdir(): Read-only file system` and
  the API had no keys). After the install it turns on Drupal core's `automated_cron` (upstream images have no cron
  process; this module runs cron after page requests, every 3 hours by default), writes
  `private/.plainkit-installed` and sets `settings.php` to mode 600. Later starts run `drush updatedb`, so a newer
  image updates the database (farmOS's own `farm_update` module then logs "Reverted config" for the configuration
  it manages; this is upstream behaviour).
- Registration: upstream default `admin_only` (checked with `drush config:get user.settings register`);
  `/user/register` answers 403.
- Image size 0.92 GB (upstream). Memory after the tests: app about 194 MB, database about 36 MB, secrets about 1 MB.

## Results

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` (both architectures) | check passed |
| Start-up | the first start runs the installer before Apache starts (the healthcheck allows 180 seconds, then 5 more tries 30 seconds apart); later starts were healthy after about 30 seconds; `drush status`: Drupal 10.6.23, database connected, profile `farm`, private files `/opt/drupal/private`. `id` in the app container is `uid=1000 gid=1000`; writing to `/opt/drupal/web` and `/etc` fails (read-only). `secrets/db_password`, `sites/default/settings.php`, `keys/private.key` and `keys/public.key` are mode 600. Only port 8080 listens (plus Docker's internal DNS on 127.0.0.11) |
| 3.5.13.2 start-up page (review of 3.5.13.1 x86: "could not be opened after installation") | a fresh install was polled every second on `/user/login`: x86 showed the "farmOS is starting" page after 22 seconds and the sign-in page after 72 seconds; aarch64 (QEMU) showed the start-up page after 27 seconds and the sign-in page after 232 seconds, so on a slow CPU the address answers long before the install ends. Later starts: the page after 18 seconds, sign-in after 21 seconds (x86) and 55 seconds (aarch64). After the switch only Apache runs in the container (no `php -S` process left). Healthy, uid 1000, wrong password refused, `admin` signs in (303 to `/user/1`). `secrets/` and `login/` are mode 700, `db_password` and `admin-password.txt` mode 600, owner 1000. `docker stop` 1.5 seconds (x86) and 1.4 seconds (aarch64), exit code 0. TOSAppSelfTestingTool `-c` passed on both architectures |
| Status report | `drush core:requirements` shows one error, "Trusted Host Settings: Not enabled" (the NAS address is not known in advance; the description says where to set it), and the warning "No update data available" before the first update check |
| Exposed files | `/sites/default/settings.php` 403, `/update.php` 403, `/core/install.php` shows "Drupal already installed", the keys are outside the web root (`/keys/private.key` 404) |
| Sign-in | a wrong password shows "Unrecognized username or password"; `admin` with the password from `login/admin-password.txt` signs in (screenshot 01 is the sign-in page) |
| Land asset | "North Rice Field", type Field, drawn as a polygon: farmOS computes 9.00 ha and shows it on the map, the Locations tree and the dashboard (screenshots 02, 03) |
| Plant asset + harvest log | plant asset "Jasmine Rice 2026" with a new plant type; harvest log "First rice harvest" for it, location North Rice Field, quantity 850 kg (weight), with a photo. The photo is stored in `private/farm/log/2026-12/` and shown through an image style (screenshot 04). Dashboard metrics count Land 1, Plant 1, Harvest 1 |
| Private files | the photo and its image style answer 200 for admin and 403 without signing in |
| Second user | People > Add user "somchai" with the role Farm Viewer (screenshot 05). He signs in, sees the dashboard and the land asset; `/asset/1/edit`, `/log/add/harvest` and `/admin/people` answer 403 |
| Visitors | without signing in, `/dashboard`, `/asset/1`, `/log/1` answer 403; the JSON:API answers with empty lists for `log/harvest`, `asset/land`, `asset/plant`, `user/user` and `taxonomy_term/plant_type` |
| API | the OAuth2 token endpoint works (it answers `invalid_client` because upstream ships no client until the module "farmOS Default API Consumer" is turned on; the description says so) |
| Password reset | there is no mail server: `/user/password` shows "Unable to send email" and logs a mail error. The description says that the administrator sets passwords |
| Uninstall + reinstall (data kept) | healthy again after 30 seconds; "No pending updates"; the assets, the log with its photo and both users are still there; admin and somchai sign in with the same passwords |
| Outbound requests | browser: map tiles from `a/b/c.tile.openstreetmap.org` on every map, and on the Locations page the hierarchy tree loads lodash and inspire-tree from `cdn.jsdelivr.net` (upstream module `inspire_tree`; without internet the tree does not show). Server: Drupal's update module asks `updates.drupal.org` once a day when cron runs. No other host while browsing dashboard, assets, logs, locations and people |

## Notes for users and reviewers

- The description (`important`) explains where the first password is and how to change it, that self-registration
  is off and how to add people with a role, that there is no mail server, the internet use (OpenStreetMap,
  updates.drupal.org), the API consumer module for Field Kit, and the Trusted Host setting in `settings.php`.
- Data: `DockerAppData/plainkit-farmos` (`db`, `sites`, `private`, `keys`, `secrets`, `login`).
- License: GPL-2.0-or-later (`profiles/farm/composer.json`, `LICENSE.txt`).
- Icon: drawn for this package (a sprout over field rows, 8 elements, under 1 KB), not the farmOS logo. The farmOS
  trademark guidelines allow the logo only unchanged, and the App Center needs an SVG without embedded images.
  "farmOS is a registered trademark of Michael Stenta" and "not affiliated with or endorsed by the farmOS project"
  are in the description, the author field and the README.
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues
