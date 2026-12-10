# Silo RELEASE.2026-12-07T07-00-00Z for TOS 7: test report

Package: `plainkit-silo` (x86_64 and aarch64), image `pgsty/silo:RELEASE.2026-12-07T07-00-00Z` (official
Silo image by PGSTY, multi-arch amd64/arm64, Docker Hub). Silo is an AGPL-3.0 fork of MinIO with the full
web console.

Environment: Ubuntu 22.04, Docker 24.0.7 / Compose v2, install simulated the way the App Center does it
(data directory owned by 1000:1000, then pull, create, start). The web console and the S3 API were used
from another machine through the host's LAN IP over plain HTTP, the way users reach them on a NAS.

## Packaging notes

- One container, single drive at `/data`. Ports: 19000 (S3 API) and 19001 (web console, the App Center
  web port). `MINIO_BROWSER_REDIRECT=off`, so the API port answers S3 requests only.
- The image's entrypoint is written for an arbitrary UID; under `user: 1000:1000` it needs no changes.
- Admin credentials: the user name is `admin`; the password is not hard-coded. A small entrypoint addition
  creates it on first start (24 random hex characters from `/dev/urandom`) in `login/admin-password.txt`
  (mode 644, so the owner can open it in the File Manager) and passes it as `MINIO_ROOT_PASSWORD`. Silo
  takes the root credentials from the environment on every start, so the file is the place to change the
  password: edit it and restart. Line endings added by an editor are stripped.
- Healthcheck: Silo's own `GET /minio/health/live` with curl.

## Results

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` (both architectures) | check passed |
| Container user | uid=1000 gid=1000 (no root, no privileged mode, no host network) |
| Start-up | healthy after about 35 s; the drive is formatted on first start |
| Console sign-in | user `admin` with the password from `login/admin-password.txt` (screenshots 01, 02) |
| Console | created the bucket "nas-backup" (screenshot 03), uploaded a file with Upload > Upload File, file listed (screenshot 04) |
| S3 API (boto3, from another machine) | list buckets, list/put/get/delete objects, presigned GET URL; a wrong secret is rejected (SignatureDoesNotMatch) |
| Access key | created an access key under Access Keys in the console; boto3 wrote and listed objects with it |
| Password change | edited `login/admin-password.txt` (with a Windows line ending), restarted: the new password works, the old one is rejected, objects intact |
| Uninstall / reinstall (data kept) | healthy again after 35 s; all objects readable, the changed password kept |

Notes for users and reviewers

- The description (`important`) gives the console port, the S3 endpoint, where the admin password is, how
  to change it, and recommends access keys for backup tools instead of the admin password.
- Data: `DockerAppData/plainkit-silo/` with `data` (objects in Silo's own format) and `login`.
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues
