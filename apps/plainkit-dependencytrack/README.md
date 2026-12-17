# Dependency-Track for TerraMaster TOS 7

Docker app package of [Dependency-Track](https://github.com/DependencyTrack/dependency-track) for the TOS 7 App Center.
Upstream project: https://github.com/DependencyTrack/dependency-track (Apache-2.0 license). Images: `dependencytrack/bundled:4.14.8-alpine`, `postgres:16.16-alpine3.25`, `alpine:3.25.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a dependency tree with one flagged component). It is not the Dependency-Track logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: Dependency-Track, Apache-2.0 license, source code at https://github.com/DependencyTrack/dependency-track.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18167` | Web UI access (container port mapped to host port 18167) |
| File System: `DockerAppData/plainkit-dependencytrack/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-dependencytrack/`:

- `db -> /var/lib/postgresql/data (PostgreSQL database with projects, components, findings, audit decisions, users, teams and API keys)`
- `data -> /data (keys for signing sessions and encrypting stored secrets, downloaded NVD and EPSS data, search indexes)`
- `login -> /login (admin-password.txt, the first password of the admin account)`
- `secrets -> /secrets (database password, generated on first start)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
Dependency-Track keeps its database (projects, uploaded SBOMs, components, findings, audit decisions, users, teams and API keys) and its vulnerability data on the NAS. Telemetry is turned off in this package. With the default settings it contacts these outside services: the NIST NVD (nvd.nist.gov) to download vulnerability data, at first start and then daily, FIRST EPSS (epss.cyentia.com) for exploit prediction scores, and public package registries (Maven Central and other Maven repositories, npm, PyPI, NuGet, RubyGems, Packagist, crates.io, Go proxy, Hex, Hackage, CPAN, Nixpkgs and GitHub) to look up the latest versions of the components in your projects, which sends component names and versions to them. These can be turned off under Administration (Vulnerability Sources, Repositories). Other services, such as GitHub Advisories, Google OSV, Sonatype OSS Index, Snyk, Trivy, VulnDB, email, LDAP or OpenID Connect sign-in and integrations like Jira or DefectDojo, are used only after you set them up.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-sign-in](screenshots/01-sign-in.png)
![02-dashboard](screenshots/02-dashboard.png)
![03-project-components](screenshots/03-project-components.png)
![04-audit-vulnerabilities](screenshots/04-audit-vulnerabilities.png)
