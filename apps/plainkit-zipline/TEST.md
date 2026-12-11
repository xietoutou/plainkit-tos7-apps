# Zipline 4.8.4 for TOS 7: test report

Package: `plainkit-zipline` (x86_64 and aarch64), images `diced/zipline:4.8.4` (official Zipline image,
multi-arch, Docker Hub), `postgres:16.16-alpine3.25` and `alpine:3.25.0`.

Environment: Ubuntu 22.04, Docker 24.0.7 / Compose v2, install simulated the way the App Center does it
(data directory owned by 1000:1000, then pull, create, start). The dashboard and the public links were
opened from another machine through the host's LAN IP over plain HTTP, the way users open them on a NAS.

## Packaging notes

- Three services, all as `user: 1000:1000`:
  - `plainkit-zipline-secrets` (alpine, read-only root, all capabilities dropped) creates a random
    database password and a random `CORE_SECRET` (session signing key) in `secrets/` (mode 600, 64 hex
    characters each) on first start and keeps them;
  - `plainkit-zipline-db`: PostgreSQL 16 with `POSTGRES_PASSWORD_FILE` (Zipline 4 needs PostgreSQL);
  - `plainkit-zipline`: the image has no `USER` and would run as root; with `user: 1000:1000` it runs as
    its own `node` user. The entrypoint reads the two secrets files, exports `DATABASE_URL` and
    `CORE_SECRET`, then runs the image's own `/zipline/entrypoint`; nothing is hard-coded.
    Files are stored with the local datasource in `DockerAppData/plainkit-zipline/uploads`.
- Start order: secrets healthy, then PostgreSQL healthy (`pg_isready`), then Zipline.
- Healthcheck: Zipline's own `GET /api/healthcheck`.
- The super administrator is created by Zipline's own setup page on first open; there is no default
  password. After setup, `POST /api/setup` is refused with 403.

## Results

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` (both architectures) | check passed |
| Container user | uid=1000 gid=1000 for all three services (no root, no privileged mode, no host network) |
| Start-up | all three healthy within a minute on first install (database initialisation), 35 s on reinstall |
| Setup page | created the super administrator `admin` (screenshot 01), then the dashboard opened (screenshot 02) |
| Upload in the dashboard | uploaded a 421 KB PNG; the dialog shows the share link (screenshot 03); the stored file and the public `/raw/` download are byte-identical to the original (same MD5) |
| Upload through the API | `POST /api/upload` with the user's API token (what ShareX, Flameshot and scripts use): 200, text file served at its `/u/` link |
| Public links | opened from a browser without a session: the file page loads (screenshot 05) and `/raw/` returns the content |
| URL shortener | `POST /api/user/urls` created a short link; opening it without a session gives 302 to the destination; listed in the dashboard (screenshot 06) |
| File list | files listed in the dashboard (screenshot 04) |
| Uninstall / reinstall (data kept) | healthy again after 35 s; signing in from a fresh browser works, all 5 files are listed through the API, the public file and the short link still work (screenshot 07) |

Notes for users and reviewers

- The description (`important`) tells users to finish the setup page right after installing (the first
  visitor creates the super administrator) and to open the site with the address others can reach,
  because share links use that address.
- Over plain HTTP the browser does not give pages clipboard access, so the copy buttons do nothing; the
  link is shown in full after each upload and can be selected and copied. With HTTPS (reverse proxy) the
  copy buttons work. This is stated in the description.
- Default limit 100 MB per file, changeable in Server Settings.
- Data: `DockerAppData/plainkit-zipline/` with `uploads`, `public`, `themes`, `db`, `secrets`.
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues
