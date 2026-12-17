# NetBox 4.7.7 for TOS 7: test report

Package: `plainkit-netbox` (x86_64 and aarch64), images `netboxcommunity/netbox:v4.7-5.1.2` (official
NetBox Docker image, NetBox 4.7.7, multi-arch, Docker Hub), `postgres:16.16-alpine3.25`,
`valkey/valkey:9.2.2-alpine3.25` and `alpine:3.25.0`.

Environment: Ubuntu 22.04, Docker 24.0.7 / Compose v2, install simulated the way the App Center does it
(data directory owned by 1000:1000, then pull, create, start). The site was opened from another machine
through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- Five services, all as `user: 1000:1000`, laid out like the upstream netbox-docker compose file:
  - `plainkit-netbox-secrets` (alpine, read-only root, all capabilities dropped) creates on first start:
    database and Valkey passwords, `secret_key` and `api_token_pepper_1` (96 hex characters each) in
    `secrets/` (mode 600), and `login/admin-password.txt` (mode 644) for the admin account;
  - `plainkit-netbox-db`: PostgreSQL 16 with `POSTGRES_PASSWORD_FILE`;
  - `plainkit-netbox-redis`: Valkey with a password and append-only persistence (task queue in DB 0,
    cache in DB 1);
  - `plainkit-netbox`: the secrets folder is mounted at `/run/secrets`, which the image's configuration
    reads natively (`_read_secret`); the entrypoint only exports `SUPERUSER_PASSWORD` from the login file
    and then runs the image's own `docker-entrypoint.sh` and `launch-netbox.sh` (migrations, superuser
    `admin`, Granian on 8080). `MEDIA_ROOT` is set to the mounted media folder as in upstream's env file;
  - `plainkit-netbox-worker`: the same image running `manage.py rqworker` for background jobs.
- Nothing is hard-coded; every password and key is random per install.
- Start order: secrets, then PostgreSQL and Valkey healthy, then NetBox healthy, then the worker.
  First start runs all database migrations (several minutes), so the NetBox healthcheck
  (`curl /login/`, as upstream's `health.sh`) has a 900 s start period.

## Results

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` (both architectures) | check passed |
| Container user | uid=1000 gid=1000 for all five services (no root, no privileged mode, no host network) |
| Start-up | first install: all five healthy after about 7 minutes (migrations); reinstall: about 1 minute |
| Sign-in | user `admin` with the password from `login/admin-password.txt` (screenshots 01, 02) |
| API token | created a v2 API token in the web UI (uses the generated pepper) and used it for the REST API |
| Inventory | through the API: site "Home Lab", manufacturer, device type, role, device `nas-01`, prefix `10.10.0.0/24`, next free IP `10.10.0.1/24` from the prefix's available-ips endpoint (screenshots 03, 04, 05) |
| Image attachment | attached a 431150-byte PNG to the site in the UI; stored in `media/image-attachments/` with a thumbnail in `media/cache/` |
| Background worker | uploaded a custom script module in the UI (stored in `scripts/inventory.py`), ran it through the API; the worker completed the job with output "1 site(s), 1 device(s)" (screenshot 06); the worker also ran NetBox's system housekeeping job |
| Uninstall / reinstall (data kept) | all healthy again; signing in from a fresh browser works, the old API token still works, site, device, script job and image attachment are there, the image downloads byte-identical (screenshot 07) |

Notes for users and reviewers

- The description (`important`) says the first start takes several minutes, where the admin password file
  is and that it is only used to create the account (change the password after signing in).
- Email is not configured in this package (stated in the description).
- Data: `DockerAppData/plainkit-netbox/` with `media`, `scripts`, `reports`, `db`, `redis`, `login`, `secrets`.
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## Package revision 4.7.7.1

Valkey is started with `--ignore-warnings ARM64-COW-BUG`. On arm64 it tests the kernel for an old copy-on-write
bug at start and exits when the test fails, which stops the app (seen in the aarch64 review of another
PlainKit package). Test with the Valkey image as uid 1000, read-only, under QEMU for arm64: without the option it
exits with code 1 at start, with it it runs and accepts connections. On amd64 the option changes nothing.
Nothing else in the package changed.
