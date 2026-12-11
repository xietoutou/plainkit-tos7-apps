# Koel 10.0.0 for TOS 7: test report

Package: `plainkit-koel` (x86_64 and aarch64). Images, both multi-arch on Docker Hub:
- `phanan/koel:10.0.0` (the upstream project's official image, unmodified);
- `postgres:16.16-alpine3.25`.

Environment: Ubuntu 22.04, Docker 24.0.7 / Compose v2. The install was simulated the way the App Center does it:
the data directory is owned by 1000:1000, then the images are pulled, created and started. The site was opened
from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- `plainkit-koel-init` (the Koel image, `user: 1000:1000`, read-only root, all capabilities dropped) runs on
  every start and idles afterwards. On first start it writes:
  - `secrets/db_password` (64 hex characters) and `secrets/app_key` (32 random bytes, base64), both mode 600;
  - `login/admin-password.txt` (18 hex characters);
  - a copy of the image's `/var/www/html/storage` into `storage`. In the image that folder belongs to
    `www-data`; Koel needs to write to it, so it lives in a folder owned by 1000.
- `plainkit-koel-db` runs PostgreSQL 16 as `user: 1000:1000`. The database port is not published.
- `plainkit-koel` runs as `user: 1000:1000`.
  - The image's entrypoint switches to `www-data` with `su`, which a non-root container cannot do, so a small
    bash wrapper does its work: it exports `DB_PASSWORD` and `APP_KEY` from the generated files and runs
    `php artisan migrate`.
  - On first start only (marker file `storage/.plainkit-admin`) it replaces the default admin password
    (`admin@koel.dev` / `KoelIsCool`) with the generated one through Koel's own `UserService::changePassword`,
    and sets the media path to `/music` through Koel's `SettingService::updateMediaPath`. A password changed
    later in the app is kept.
  - Apache cannot listen on port 80 without root, so a copy of the Apache configuration in `/tmp` listens on
    8080, which is published as 18099. Koel's own Apache settings (X-Sendfile for `/music`) are unchanged.
  - Laravel logs go to the container log (`LOG_CHANNEL=stderr`).
- The image's volumes `storage/app/public/images` and `storage/search-indexes` are bind-mounted to `images`
  and `search-indexes`, so Docker does not create anonymous volumes owned by `www-data` for them.
- Healthchecks: Koel `GET /sw.js` (the upstream healthcheck path); PostgreSQL `pg_isready`; init: generated
  files present.

## Results

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` (both architectures) | check passed |
| Container user | uid=1000 for Koel, PostgreSQL and the init container |
| Start-up | all three containers healthy in about 35 seconds |
| Admin password | `admin@koel.dev` with the default `KoelIsCool` is refused (401); with the generated password it signs in (200). Sign-in page: screenshot 01 |
| Library scan | 4 tagged test tracks (MP3 and OGG, two artists, two albums) were copied into `music`. Settings > Media Path already shows `/music`; Save & Scan imported all 4 with the right title, artist and album, and the home page then lists both albums (screenshot 02) |
| Accounts | the admin added the user Sam under Settings > Users > Add (screenshot 03). The form requires at least 10 characters with a symbol; Sam can sign in |
| Playback | double-clicking "Morning Light" in All Songs plays it in the browser (`audio` element playing, screenshot 04) |
| Upload | `uploaded-tune.mp3` uploaded on the Upload page shows as Done (screenshot 05) and appears in the library; the file is stored under `music/__KOEL_UPLOADS_$1__/` |
| Playlists | Sam created the playlist "Road Trip" with the 3 Test Band songs and sees it in his sidebar (screenshot 06). Albums view: screenshot 07 |
| Uninstall + reinstall (data kept) | admin and Sam sign in with the same passwords; all 5 songs and Sam's playlist are there, and the uploaded song streams (HTTP 206, `audio/mp3`) (screenshot 08) |

## Notes for users and reviewers

- The description (`important`) explains:
  - the admin e-mail and where the password is;
  - how to add music (copy into `music`, then Save & Scan) and that uploads are saved there too;
  - how to add accounts, the password rules, and where to change e-mail and password;
  - that features marked Plus need a paid Koel Plus license (the free version is MIT and fully usable).
- License: Koel is MIT. Koel Plus is an optional paid license from the author; this package does not include one.
- Data: `DockerAppData/plainkit-koel` (`music`, `db`, `storage`, `images`, `search-indexes`, `secrets`, `login`).
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues
