# OpenHabitTracker 1.2.7 for TOS 7: test report

Package: `plainkit-openhabittracker` (x86_64 and aarch64). Images, both multi-arch on Docker Hub:
- `jinjinov/openhabittracker:1.2.7` (the upstream author's official image);
- `alpine:3.25.0`.

Environment: Ubuntu 22.04, Docker 24.0.7 / Compose v2. The install was simulated the way the App Center does it:
the data directory is owned by 1000:1000, then the images are pulled, created and started. The site was opened
from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- `plainkit-openhabittracker-secrets` (alpine, read-only root, all capabilities dropped) writes two files on
  first start:
  - a random 64-hex-character JWT signing key to `secrets/jwt_secret` (mode 600);
  - a random 18-hex-character admin password to `login/admin-password.txt`.
- `plainkit-openhabittracker` runs as `user: 1000:1000`.
  - OpenHT reads the admin password and the JWT key only from environment variables. A small bash wrapper exports
    them from the generated files, then starts `dotnet /app/OpenHT.dll`. Nothing is hardcoded in the compose file.
  - The built-in log viewer (WatchDog) writes its LiteDB file to the working directory, and `/app` is not
    writable for uid 1000. The app therefore runs from `data/watchdog`, with `ASPNETCORE_CONTENTROOT=/app`.
  - The database, the ASP.NET data-protection keys and the WatchDog logs all stay under the data volume.
- Port 8080 is published as 18096. The image has no curl or wget, so the healthcheck is an HTTP request to
  `/login` through bash's `/dev/tcp`.

## Results

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` (both architectures) | check passed |
| Container user | uid=1000 for both containers |
| Start-up | healthy in about 35 seconds |
| Default credentials | `admin`/`admin` is refused (401). The generated password from `login/admin-password.txt` works in the API and on the sign-in page (screenshot 01) |
| Habits, tasks, notes | as admin, created two habits, a task and a note through the UI, and the API returned all of them. Ticked today's box on a habit: the week summary changed to "1 out of 2 done" and one completion record was stored (screenshot 02) |
| Family account | admin created the account `family` (200); it is listed under Account > Accounts (screenshot 03) |
| Separate data | `family` signs in and sees none of admin's habits. Its own habit "Read 20 pages" and task "Buy school supplies" were created (screenshots 04, 05). Admin's habits are unchanged |
| Changing the admin password | wrote a new password to `login/admin-password.txt` and restarted the app. The new password works (200) and the old one is refused (401). The original password was then restored the same way |
| Lockout | after five wrong passwords for `family`, the correct password is also refused (401) |
| Uninstall + reinstall (data kept) | admin and family sign in with the same passwords; all habits, tasks and the completion are still there (screenshot 06) |

## Notes for users and reviewers

- The description (`important`) explains:
  - the admin login and how to change its password (edit the file, restart);
  - how the admin adds and resets family accounts;
  - that each account sees only its own data;
  - the lockout after wrong passwords.
- Data: `DockerAppData/plainkit-openhabittracker` (`data`, `secrets`, `login`).
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues
