# Dependency-Track 4.14.8 for TOS 7: test report

Package: `plainkit-dependencytrack` (x86_64 and aarch64: `dependencytrack/bundled:4.14.8-alpine`, the official
Dependency-Track image (API server and web frontend in one container) published by the project on Docker Hub for
amd64 and arm64, plus `postgres:16.16-alpine3.25` and `alpine:3.25.0` for the database password). The images are
used unmodified (Dependency-Track: Apache-2.0).

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the images are pulled, created and started. Dependency-Track was used
from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. The test SBOM was a
small CycloneDX file written for this test (log4j-core 2.14.1, lodash 4.17.15, requests 2.19.0).

## Packaging notes

- All three services run as `1000:1000`. The app service drops all capabilities and sets `no-new-privileges`. The
  bundled image serves the frontend and the API on one port (8080, published as 18167), so the frontend needs no
  fixed API address and works with any NAS IP.
- Database: PostgreSQL 16 instead of the embedded H2 database, which upstream does not recommend for real use. Its
  password is generated on first start by the small `secrets` service (mode 600) and exported before Java starts.
  The java command line is the image's own CMD.
- `umask 077` before Java starts: Dependency-Track creates `data/.dependency-track/keys` (`private.key` signs
  sessions, `secret.key` encrypts stored credentials). With the image default these files were 644 and readable by
  any NAS user with access to the app folder. In the package they are 600.
- Telemetry: `TELEMETRY_SUBMISSION_ENABLED_DEFAULT=false` (upstream's switch for the first start). The setting is
  `false` after the first start and nothing is sent (without it, Dependency-Track sends its system ID, version and
  database type one minute after the start and then daily).
- First password: Dependency-Track creates admin / admin and forces a password change at the first sign-in. On
  first start a background step (double fork, so tini reaps it) waits until the API answers, checks that the
  login of admin / admin answers `FORCE_PASSWORD_CHANGE`, sets a random password through
  `api/v1/user/forceChangePassword` and writes it to `login/admin-password.txt` (mode 644). It does nothing once
  that file exists or when admin / admin no longer works, so it never changes a password the user has set.
- Health check: the image's own check, `GET /health`. The start period is 300 s.

## Results (x86_64)

| Test | Result |
|---|---|
| Fresh install: all three services healthy after 20 s, app process uid 1000, CapEff 0, NoNewPrivs 1, only bind mounts, no leftover processes | PASS |
| `login/admin-password.txt` created (user admin, random 29-character password, mode 644). admin / admin answers `INVALID_CREDENTIALS`, the file's password logs in without a forced change. Keys, `id.system` and the database password file mode 600 | PASS |
| Anonymous: `api/v1/project`, `api/v1/component/identity`, `api/v1/user/managed`, `api/v1/team`, `api/v1/configProperty`, `api/v1/vulnerability` all 401. Wrong password 401 | PASS |
| Browser sign-in from the LAN IP, Dashboard, Projects, project Components and Audit Vulnerabilities pages work | PASS |
| Project created, SBOM uploaded (`PUT /api/v1/bom`): 3 components and their licenses shown, outdated versions flagged | PASS |
| NVD mirror on first start: all yearly feeds 2002 to 2026 downloaded from nvd.nist.gov and imported in about 67 minutes, then EPSS scores. After a reanalysis the test project has 15 findings (log4j-core 10 including CVE-2021-44228, lodash 5), dashboard metrics and exploit predictions shown | PASS |
| Telemetry: `submission.enabled=false`, no submission time or data after more than a minute, no telemetry lines in the log | PASS |
| Regular user created by admin (no team): 403 on projects, users, teams and settings, cannot create projects or change settings | PASS |
| Restart: healthy after 20 s, the password step does not run again | PASS |
| `docker kill` then start: healthy, admin login works | PASS |
| Uninstall and reinstall with data kept: healthy after 20 s, admin and the second user can log in | PASS |
| Memory: about 450 MB after start, about 620 MB at most during the NVD import. PostgreSQL about 100 MB | PASS |
| Disk after the first full import: about 3.2 GB NVD mirror files, 240 MB search index, 2.9 GB database | INFO |

## aarch64

The arm64 images (`docker image inspect` reports arm64 for all three) were installed the same way under QEMU
user-mode emulation (binfmt) with the same compose file: all three services healthy after 155 s (emulation is much
slower than real hardware), `uname -m` aarch64, app process uid 1000, the password step wrote
`login/admin-password.txt`, admin login with it works, anonymous `api/v1/project` 401, a project was created and
the test SBOM uploaded (3 components). The NVD import was not run to the end under emulation.

## Outside services

Telemetry is off. With the default settings Dependency-Track contacts nvd.nist.gov (NVD feeds, at first start and
then daily), epss.cyentia.com (EPSS scores) and public package registries (Maven Central and other Maven
repositories, npm, PyPI, NuGet, RubyGems, Packagist, crates.io, Go proxy, Hex, Hackage, CPAN, Nixpkgs, GitHub) to
look up the latest versions of the components in uploaded SBOMs. Sonatype OSS Index is enabled upstream but skipped
without an API token (the log says that no API token is set for OSS Index and the analysis is skipped). GitHub
Advisories, Google OSV, Snyk, Trivy, VulnDB, email, LDAP, OpenID Connect and the integrations are off until they
are set up.

## Notes for users

- Sign in as admin with the password from `login/admin-password.txt`. Change it with the user icon at the top right
  > Change Password. The login file keeps the first password and is not updated.
- Vulnerabilities are found only after the first NVD import is done (about an hour after the first start).
- SBOMs can be uploaded in the project's Components tab (Upload BOM) or from a build pipeline with a team API key
  (Administration > Access Management > Teams).
