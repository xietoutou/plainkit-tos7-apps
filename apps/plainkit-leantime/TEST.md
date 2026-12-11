# Leantime 3.17.0 for TOS 7: test report

Package: `plainkit-leantime` (x86_64 and aarch64), images `leantime/leantime:3.17.0` (official Leantime
image, multi-arch, Docker Hub), `mariadb:11.8.10-noble` and `alpine:3.25.0`.

Environment: Ubuntu 22.04, Docker 24.0.7 / Compose v2. The install was simulated the way the App Center does it:
the data directory is owned by 1000:1000, then the images are pulled, created and started. The site was opened from another machine
through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- Three services, all as `user: 1000:1000`:
  - `plainkit-leantime-secrets` (alpine, read-only root, all capabilities dropped) creates the MariaDB user
    and root passwords and the session key on first start. Each is 64 hex characters, stored in `secrets/` with mode 600.
  - `plainkit-leantime-db`: MariaDB 11.8 with `MARIADB_PASSWORD_FILE` / `MARIADB_ROOT_PASSWORD_FILE`,
    utf8mb4, and the image's own `healthcheck.sh`.
  - `plainkit-leantime`: the image already runs as `www-data` (uid 1000) with nginx + PHP-FPM on 8080. It reads
    `LEAN_DB_PASSWORD_FILE` and `LEAN_SESSION_PASSWORD_FILE` natively, so nothing is hard-coded and there is
    no custom entrypoint. Telemetry is off.
- Upstream `docker-compose.yml` mounts the same folders that this package mounts:
  - `userfiles` and `public/userfiles` for uploads;
  - `app/Plugins` for plugins (empty in the image);
  - `storage/logs` for the log.
- No app URL is set, so links and redirects follow the address the site is opened with. The healthcheck is
  `GET /auth/login`.

## Results

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` (both architectures) | check passed |
| Container user | uid=1000 gid=1000 for all three services (no root, no privileged mode, no host network) |
| Start-up | all healthy in about 40 seconds (first install and reinstall) |
| First-visitor setup | the first visit goes to `/install`. Email, name and company create the database and the admin, then the invitation page sets the password, which leads to the dashboard (screenshots 01–03) |
| Use | created the welcome task, a project "NAS migration" and a to-do with a description (shown on the Kanban board) (screenshots 04, 05) |
| File upload | uploaded a file to the project's files; it is stored in `userfiles/` and downloads byte-identical (screenshot 06) |
| More users without email | invited a second user, opened the user, used "Copy Invitation Link", opened the link in another browser and set a password. The new user can sign in |
| Uninstall / reinstall (data kept) | all healthy again. Signing in from a fresh browser works, and the project, to-do and welcome task are still there. The uploaded file downloads byte-identical (screenshot 07) |

## Notes for users and reviewers

- The description (`important`) says that the first person to open the site creates the administrator account,
  so it should be opened right after installing.
- Email is not configured. Invitations and password resets are not mailed; the description explains the
  "Copy Invitation Link" way to add users.
- Upstream issue, not caused by the packaging: Leantime 3.17.0 shows file-type thumbnails from
  `/dist/images/thumbs/`, which does not exist in the upstream image, so the file icon in screenshot 06 is a
  broken image. The file itself works.
- Data: `DockerAppData/plainkit-leantime/` with `userfiles`, `public-userfiles`, `plugins`, `logs`, `db`, `secrets`.
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues
