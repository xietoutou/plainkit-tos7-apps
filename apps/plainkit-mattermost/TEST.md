# Mattermost 12.1.1 (Team Edition) for TOS 7: test report

Package: `plainkit-mattermost`, **x86_64 only**: upstream publishes `mattermost/mattermost-team-edition` for
amd64 only, so no aarch64 package is offered. Images, all on Docker Hub:
- `mattermost/mattermost-team-edition:12.1.1` (the upstream project's official Team Edition image, unmodified;
  12.1.1 is the latest patch release of 12.1, chosen over the two-day-old 12.2.0);
- `postgres:16.16-alpine3.25` (Docker official image);
- `alpine:3.25.0`.

License: the Mattermost source code is AGPL-3.0 (Apache-2.0 for some parts); the compiled Team Edition
binaries in the official image are licensed by Mattermost, Inc. under the MIT license (see LICENSE.txt
upstream). No enterprise code is enabled.

Environment: Ubuntu 22.04, Docker 24.0.7 / Compose v2. The install was simulated the way the App Center does it:
the data directory is owned by 1000:1000, then the images are pulled, created and started. The site was opened
from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- The image has no shell, so Mattermost cannot read a password file from the environment at start-up.
  `plainkit-mattermost-secrets` (alpine, read-only root, all capabilities dropped) therefore creates
  `secrets/db_password` (mode 600) for PostgreSQL (`POSTGRES_PASSWORD_FILE`) and, if it does not exist yet, a
  minimal `config/config.json` (mode 600) with the listen address and the database connection. Mattermost
  fills in all other settings with their defaults and keeps the file at mode 600. Existing files are never
  overwritten, so settings changed in the System Console stay.
- The initial config also turns the Calls plugin off: calls need a UDP media port reachable at the NAS
  address, which a fixed package cannot know. Users can turn it on in the System Console.
- All three containers run as `user: 1000:1000` (`id` in the PostgreSQL and secrets containers; the Mattermost
  process shows uid 1000 in `docker top`). Every folder the image declares as a volume (`config`, `data`,
  `logs`, `plugins`, `client/plugins`) is bound to the data folder, so no anonymous volumes owned by the
  image's uid 2000 are created.
- Healthcheck: the image's own check (`mmctl system status --local`) panics as uid 1000 because the image has
  no passwd entry for that uid, and the image has no shell, curl or wget. The healthcheck therefore runs the
  server binary (`mattermost version`). It shows the container can run programs but not that the web server
  answers, so the HTTP side was checked separately: `/api/v4/system/ping` returned 200 in every run below.
  PostgreSQL: `pg_isready`; secrets: both files present.
- `MM_LOGSETTINGS_ENABLEDIAGNOSTICS=false` turns off upstream's usage telemetry.
- Memory after the tests: Mattermost about 360 MB, PostgreSQL about 50 MB.

## Results

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` (x86_64) | check passed |
| Container user | uid=1000 for all three containers; all data files owned by 1000 |
| Start-up | containers healthy in about 35 seconds; the web page answers about 30 seconds after start |
| First account | the first visitor creates the account (screenshot 01: onboarding after sign-up), names the organisation, and lands in Town Square as system administrator |
| Post with a file | a message with an attached text file was posted in Town Square (screenshot 02) |
| Open sign-up | after the first account, `POST /api/v4/users` without an invitation is refused: 403 `api.user.create_user.no_open_server` |
| Invite link | a second user signed up with the team's invite link and sent the admin a direct message, which the admin sees (screenshot 03) |
| System Console | the Site URL was saved under Environment > Web Server (screenshot 04) and read back through the API, so `config.json` is writable |
| Uninstall + reinstall (data kept) | the admin logs in again; the message, the file, the direct message and the Site URL are still there (screenshot 05) |

Upstream behaviour seen in the logs and left as is: Playbooks needs a paid license and stays inactive; the
Agents (AI) plugin starts only after the Site URL is set; the default SMTP test fails until a mail server is
configured.

## Notes for users and reviewers

- The description (`important`) explains:
  - that the first account becomes the system administrator, so it should be created right after installing,
    and that later accounts need an invitation or are created in the System Console;
  - setting the Site URL to `http://NAS-IP:18102`;
  - that email needs SMTP settings, calls are off, Playbooks needs a paid license;
  - that the package is x86_64 only.
- Data: `DockerAppData/plainkit-mattermost` (`config`, `data`, `db`, `plugins`, `client-plugins`, `logs`, `secrets`).
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues
