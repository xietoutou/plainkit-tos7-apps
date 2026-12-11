# Apache Guacamole 1.6.0 for TOS 7: test report

Package: `plainkit-guacamole` (x86_64 and aarch64). Images, all multi-arch on Docker Hub:
- `guacamole/guacamole:1.6.0` (official Apache Guacamole web application);
- `guacamole/guacd:1.6.0` (official proxy daemon);
- `postgres:16.16-alpine3.25`.

Environment: Ubuntu 22.04, Docker 24.0.7 / Compose v2. The install was simulated the way the App Center does it:
the data directory is owned by 1000:1000, then the images are pulled, created and started. The site was opened
from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- Four services, all as `user: 1000:1000`:
  - `plainkit-guacamole-init` uses the Guacamole image with a read-only root and all capabilities dropped. On first
    start it creates:
    - the PostgreSQL password, 64 hex characters, in `secrets/` with mode 600;
    - the guacadmin password, 18 hex characters, in `login/admin-password.txt`;
    - the database schema, taken from the image's own `initdb.sh --postgresql`, in `initdb/001-schema.sql`;
    - `initdb/002-admin-password.sh`, which replaces the schema's default `guacadmin`/`guacadmin` password with the
      generated one, using a random salt and salted SHA-256 (the format Guacamole uses).

    PostgreSQL runs both files only when it creates the database, so the default password is never active.
  - `plainkit-guacamole-db`: PostgreSQL 16, `POSTGRES_PASSWORD_FILE`, healthcheck `pg_isready`.
  - `plainkit-guacamole-guacd`: the image already runs as uid 1000. The healthcheck is the image's own `nc -z 4822`.
  - `plainkit-guacamole`: the image builds `GUACAMOLE_HOME` and the Tomcat base under `/tmp` on every start, so `/tmp`
    is a tmpfs and no volume is needed. `WEBAPP_CONTEXT=ROOT` serves it at `/`. Guacamole reads the database
    password only from `POSTGRESQL_PASSWORD`, so a one-line wrapper exports it from the secret file and then
    runs the image's `entrypoint.sh` unchanged. The healthcheck is `curl /`.
- The image's brute-force protection (`guacamole-auth-ban`) stays enabled with its defaults.

## Results

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` (both architectures) | check passed |
| Container user | uid=1000 for all four containers |
| Start-up | all four healthy in about 60 seconds on first start (schema import included) |
| Default credentials | `guacadmin`/`guacadmin` is refused (HTTP 403); the generated password from `login/admin-password.txt` works (screenshots 01, 02) |
| SSH connection | created an SSH connection to a test OpenSSH server on the same Docker network and opened it in the browser. Typed `echo hello-from-guacamole; uname -sr; whoami`; the output appears in the terminal (screenshot 03) |
| Connections / users | the connection is listed in Settings > Connections (screenshot 04). A second user `family` was created and given access to the connection; that user can sign in (screenshot 05) |
| History | the session is recorded in Settings > History (screenshot 06) |
| Failed-login ban | after repeated wrong passwords the API answers 429 "Too many failed authentication attempts", and the correct password is refused too; about 5 minutes later the correct password works again |
| Uninstall + reinstall (data kept) | guacadmin signs in with the same password; the connection, the user `family` and both history entries are still there. The SSH connection opens and runs a command again (screenshot 07) |

RDP and VNC need a Windows or desktop target, which this test setup does not have. They use the same guacd
container as SSH. The optional `drive` folder (RDP drive redirection) is mounted but was not exercised.

## Notes for users and reviewers

- The description (`important`) explains:
  - where the guacadmin password is, and that it should be changed in Preferences;
  - that targets must be reachable from the NAS and have remote access enabled;
  - the failed-login ban;
  - to keep it on the home network or behind HTTPS;
  - the `/drive` path for RDP file transfer.
- Data: `DockerAppData/plainkit-guacamole` (`db`, `drive`, `initdb`, `secrets`, `login`).
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues
