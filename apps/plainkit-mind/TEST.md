# MIND 1.5.4 for TOS 7: test report

Package: `plainkit-mind` (x86_64 and aarch64). Images, both multi-arch on Docker Hub:
- `mrcas/mind:v1.5.4` (the upstream author's official image);
- `alpine:3.25.0`.

Environment: Ubuntu 22.04, Docker 24.0.7 / Compose v2. The install was simulated the way the App Center does it:
the data directory is owned by 1000:1000, then the images are pulled, created and started. The site was opened
from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- `plainkit-mind-secrets` (alpine, read-only root, all capabilities dropped) writes a random 18-hex-character
  admin password to `login/admin-password.txt` on first start.
- `plainkit-mind` runs as `user: 1000:1000`. The image's own entrypoint only switches users with gosu (`PUID`),
  which is not needed here, so MIND is started directly. The command is `python3 /app/MIND.py` with the database
  and log folders on the volumes, and host/port fixed at `0.0.0.0:8080`.
- MIND creates its admin account with the built-in password `admin` when the database is new. To avoid a default
  password, a `sitecustomize.py` written to `/tmp` (tmpfs, via `PYTHONPATH`) replaces that constant with the
  generated password before MIND loads. MIND starts its worker as a subprocess, which inherits the same
  environment. Nothing else in MIND is changed, and an existing admin account is never modified.
- Port 8080 is published as 18095. The healthcheck is an HTTP request to `/` with the image's Python.

## Results

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` (both architectures) | check passed |
| Container user | uid=1000 for both containers |
| Start-up | healthy in about 30 seconds; "Registering user with username admin" in the log |
| Default credentials | `admin`/`admin` is refused (401); the generated password from `login/admin-password.txt` works and opens the admin panel (screenshots 01, 02) |
| Accounts | created the normal user `alice` through the sign-up API (201) and signed in |
| Notification service | added the Apprise URL `json://mind-recv:9000/notify`, which points to a test webhook receiver on the app network. The test notification arrived at the receiver (screenshot 04) |
| Reminders | created a one-time reminder due 45 seconds later, a weekly repeating reminder and a template (screenshot 03). The receiver got `{"title": "Take the bins out", "message": "Sent by MIND on the NAS"}` at the due time. Afterwards the one-time reminder is gone and the weekly one remains (screenshot 05) |
| Backups | the admin panel shows the automatic database backup in `/app/db` (screenshot 02) |
| Uninstall + reinstall (data kept) | admin and alice sign in with the same passwords; the weekly reminder, the notification service and the template are still there (screenshot 06) |

## Notes for users and reviewers

- The description (`important`) explains:
  - the admin login and how to change its password;
  - that reminders are made with a normal account;
  - the "Allow New Accounts" switch;
  - Apprise URL examples;
  - that the NAS needs internet access for notifications.
- Data: `DockerAppData/plainkit-mind` (`db`, `logs`, `login`).
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues
