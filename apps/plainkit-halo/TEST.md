# Halo 2.27.4 for TOS 7: test report

Package: `plainkit-halo` (x86_64 and aarch64), images `halohub/halo:2.27.4` (official Halo image,
multi-arch, Docker Hub), `postgres:16.16-alpine3.25` and `alpine:3.25.0`.

Environment: Ubuntu 22.04, Docker 24.0.7 / Compose v2, install simulated the way the App Center does it
(data directory owned by 1000:1000, then pull, create, start). The site and the console were opened from
another machine through the host's LAN IP over plain HTTP, the way users open them on a NAS.

## Packaging notes

- Three services, all as `user: 1000:1000`:
  - `plainkit-halo-secrets` (alpine, read-only root, all capabilities dropped) creates a random database
    password in `secrets/db_password` (mode 600, 64 hex characters) on first start and keeps it;
  - `plainkit-halo-db`: PostgreSQL 16 with `POSTGRES_PASSWORD_FILE`, as Halo's documentation recommends
    for real sites (H2 is meant for trying Halo out);
  - `plainkit-halo`: the image normally runs as root with its work folder in `/root/.halo2`. The package
    sets `HALO_WORK_DIR=/data` (and the matching `SPRING_CONFIG_LOCATION`) so attachments, themes,
    plugins, backups, the search index, logs and keys live in `DockerAppData/plainkit-halo/halo`. The
    entrypoint is the image's own `java ... -jar application.jar` with the R2DBC connection added; the
    database password is read from the secrets file, nothing is hard-coded.
- Start order: secrets healthy, then PostgreSQL healthy (`pg_isready`), then Halo.
- Healthcheck: Halo's own `GET /actuator/health/readiness` with curl.
- The administrator is created by Halo's own setup page on first open (language, external URL, site title,
  account); there is no default password. After setup the page redirects to the console and refuses
  further setup requests.

## Results

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` (both architectures) | check passed |
| Container user | uid=1000 gid=1000 for all three services (no root, no privileged mode, no host network) |
| Start-up | all three healthy after about 35 s; Halo starts in about 8 s once the database is ready |
| Setup page | external URL pre-filled with the browser address; site "My NAS Blog", account `admin` (screenshot 01); Halo installed its preset theme and plugins and opened the console (screenshot 02) |
| Content | created and published the post "Hello from the NAS" (screenshot 03); it appears on the public home page and at `/archives/hello-from-the-nas` (screenshots 04, 05) |
| Attachments | uploaded a PNG to the default storage policy; stored in `halo/attachments/upload/`, downloaded byte-identical from `/upload/nas-photo.png` |
| Backup | created a backup in the console: Succeeded, 24 MB zip in `halo/backups/` (screenshot 06) |
| After setup | `GET` and `POST /system/setup` redirect to the console |
| Uninstall / reinstall (data kept) | healthy again after 35 s; sign-in works, both posts published, the attachment listed, the post page still served |

Notes for users and reviewers

- The description (`important`) tells users to finish the setup page right after installing (the first
  visitor creates the administrator), explains the external URL field and the password character rule.
- Halo applies its own login rate limit; repeated wrong passwords are refused for a while.
- Data: `DockerAppData/plainkit-halo/` with `halo`, `db`, `secrets`.
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues
