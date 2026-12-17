# SonarQube Community Build 26.12 for TOS 7: test report

Package: `plainkit-sonarqube` (x86_64 and aarch64: `sonarqube:26.12.0.136340-community`, the Docker Official Image
of SonarQube Community Build maintained by SonarSource, for amd64 and arm64, plus `postgres:16.16-alpine3.25` and
`alpine:3.25.0` for the database password). The images are used unmodified (SonarQube: LGPL-3.0).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the images are pulled, created and started. SonarQube was used from
another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. The analyzed code was a
10-line demo project written for this test.

## Packaging notes

- All three services run as `1000:1000`. The SonarQube service drops all capabilities and sets `no-new-privileges`.
  Port 9000 is published as 18166.
- Database: PostgreSQL 16. Its password is generated on first start by the small `secrets` service (mode 600) and
  read by SonarQube from `/secrets` at start, so it is not stored in the compose file.
- Elasticsearch (embedded in SonarQube): an app cannot raise the kernel setting `vm.max_map_count` on a NAS, so the
  package sets `SONAR_ES_BOOTSTRAP_CHECKS_DISABLE=true` and `-Dnode.store.allow_mmap=false` (Elasticsearch then uses
  no memory-mapped index files and does not need that setting).
- Telemetry: `SONAR_TELEMETRY_ENABLE=false`. The log shows "Sharing of SonarQube statistics is disabled."
- First password: SonarQube creates the account admin / admin and only asks for a new password at the first
  sign-in. On first start a background step in the app container waits until SonarQube is up and checks that
  admin / admin still works. It then sets a random password (`api/users/change_password`) and writes it to
  `login/admin-password.txt` (mode 644). It does nothing once that file exists or when admin / admin no longer works,
  so it never changes a password the user has set. `sonar.forceAuthentication` stays at its default `true`.
- Health check: `api/system/status` reports `UP`. The start period is 300 s because the first start creates the
  database schema.

## Results (x86_64)

| Test | Result |
|---|---|
| Fresh install: all three services healthy after 50 to 70 s, SonarQube process uid 1000, CapEff 0, NoNewPrivs 1, only bind mounts | PASS |
| `login/admin-password.txt` created (user admin, random 29-character password, mode 644). `admin / admin` rejected (`valid:false`), the file's password accepted, no forced password change | PASS |
| Anonymous: `api/projects/search`, `api/issues/search`, `api/users/search`, `api/system/info`, `api/settings/values` all 401. The sign-in page loads, a wrong password is rejected | PASS |
| Browser sign-in from the LAN IP with the file's password, Projects, project Summary and Issues pages work | PASS |
| Analysis: project created, analysis token generated, `sonarsource/sonar-scanner-cli:12.5` run against the server: EXECUTION SUCCESS. 2 issues found (python:S1764, javascript:S3516), measures shown (10 lines, 1 bug, 1 code smell, quality gate Passed) | PASS |
| Regular user created by admin: gets 403 on `api/system/info`, `api/users/create` and `api/settings/set`. Default global permissions of new users (Execute Analysis, Create Projects) are SonarQube's own defaults | PASS |
| Restart of the app service: healthy after 25 s, the password step does not run again, data kept | PASS |
| `docker kill` then start: healthy after 25 s, login and project data intact | PASS |
| Uninstall and reinstall with data kept: healthy after 45 s, admin and the second user can log in, project and measures kept | PASS |
| Memory: about 2.4 GB right after start, about 3.0 GB after an analysis (SonarQube runs web server, compute engine and Elasticsearch as three Java processes). PostgreSQL about 120 MB | PASS |
| Disk: about 1 GB of images, about 750 MB of data after the first start (search index, temp files, database) | INFO |

## aarch64

The arm64 images were pulled and started under QEMU user-mode emulation (binfmt). The database and secrets services
were healthy. SonarQube's embedded Elasticsearch 9.4 stops at start with
`seccomp unavailable: CONFIG_SECCOMP not compiled into kernel`: since Elasticsearch 8.0 it always installs its system
call filter (not user-configurable, `Elasticsearch.java` in Elasticsearch 9.4.10), and QEMU user-mode emulation does
not provide seccomp. On a real arm64 Linux kernel with `CONFIG_SECCOMP` (the normal case, Docker uses it for its own
default profile) this check passes, as it does on x86_64 above. The compose file is the same for both
architectures.

## Outside services

SonarQube sends no usage data in this package (telemetry off). With default settings it reads the list of new
versions and Marketplace plugins from downloads.sonarsource.com. Plugins are downloaded only when an administrator
installs one. DevOps platform integrations (GitHub, GitLab, Bitbucket, Azure DevOps), LDAP or SAML sign-in and email
notifications are used only after they are set up.

## Notes for users

- The first start takes a few minutes. Sign in as admin with the password from `login/admin-password.txt`.
- To analyze code: Create Project > Local project, choose Locally, and run the scanner command SonarQube shows on the
  computer that has the code, with `http://NAS-IP:18166` as the server URL.
- The password can be changed under My Account > Security. The login file keeps the first password and is not
  updated.
- SonarQube needs about 3 GB of free memory.
