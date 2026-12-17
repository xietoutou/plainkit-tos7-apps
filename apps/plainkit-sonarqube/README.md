# SonarQube Community Build for TerraMaster TOS 7

Docker app package of [SonarQube Community Build](https://github.com/SonarSource/sonarqube) for the TOS 7 App Center.
Upstream project: https://github.com/SonarSource/sonarqube (LGPL-3.0 license). Images: `sonarqube:26.12.0.136340-community`, `postgres:16.16-alpine3.25`, `alpine:3.25.0` (Docker Hub).
This package only adds the TOS 7 packaging files (config.ini, language file, icon, docker-compose.yml);
the application itself is the unmodified upstream image. The icon was drawn for this package (a magnifying glass over lines of code with a check mark). It is not the SonarQube logo.

Packaged by PlainKit. Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## License and source

- Application: SonarQube Community Build, LGPL-3.0 license, source code at https://github.com/SonarSource/sonarqube.
  The upstream copyright and license notices are kept unchanged inside the upstream images.
- Packaging files in this folder: MIT license (see the repository root), build script `build.py` in this repository.

## Permissions

| Permission | Justification |
|---|---|
| Network: Port `18166` | Web UI access (container port mapped to host port 18166) |
| File System: `DockerAppData/plainkit-sonarqube/` | Runtime data storage |
| User: `1000:1000` (non-root) | Isolated service execution |
| Shared Folder: None | No user data access required |

## Runtime files

All runtime data is written under `/Volume<N>/DockerAppData/plainkit-sonarqube/`:

- `db -> /var/lib/postgresql/data (PostgreSQL database with projects, analysis results, issues, users, tokens and settings)`
- `data -> /opt/sonarqube/data (Elasticsearch search indexes, rebuilt from the database if deleted)`
- `extensions -> /opt/sonarqube/extensions (plugins installed from the Marketplace or copied in)`
- `logs -> /opt/sonarqube/logs (log files)`
- `temp -> /opt/sonarqube/temp (temporary files, cleaned at each start)`
- `login -> /login (admin-password.txt, the first password of the admin account)`
- `secrets -> /secrets (database password, generated on first start)`

No files are written outside the application data root.

## Privacy

The packaging files add no analytics or telemetry, and PlainKit receives no data from your NAS.
SonarQube keeps its database (projects, analysis results, issues, users, tokens and settings) and its search indexes on the NAS. Analysis runs on the computers where you start a scanner, which send the source files and results to this server only. Usage statistics (telemetry) are turned off in this package. With the default settings SonarQube contacts downloads.sonarsource.com regularly to read the list of new versions and Marketplace plugins (Administration > Marketplace), and downloads a plugin from its publisher only when an administrator installs it. Other outside services, such as GitHub, GitLab, Bitbucket or Azure DevOps, LDAP or SAML sign-in and email notifications, are contacted only after you set them up.
Retention, deletion, your rights and security measures: [Privacy Policy](https://xietoutou.github.io/plainkit-tos7-apps/privacy/).

## Screenshots

![01-sign-in](screenshots/01-sign-in.png)
![02-projects](screenshots/02-projects.png)
![03-project-overview](screenshots/03-project-overview.png)
![04-issues](screenshots/04-issues.png)
