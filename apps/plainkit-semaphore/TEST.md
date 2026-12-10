# Semaphore UI 2.20.24 for TOS 7: test report

Package: `plainkit-semaphore` (x86_64 and aarch64), image `semaphoreui/semaphore:v2.20.24` (official
Semaphore UI image, multi-arch amd64/arm64, Docker Hub).

Environment: Ubuntu 22.04, Docker 24.0.7 / Compose v2, install simulated the way the App Center does it
(data directory owned by 1000:1000, then pull, create, start). The web UI was opened from another machine
through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- One container, no database server: Semaphore's supported SQLite backend (`SEMAPHORE_DB_DIALECT=sqlite`),
  database in `data/database.sqlite`.
- The image runs as uid 1001; it works unchanged under `user: 1000:1000` because every path it writes to
  (`/etc/semaphore`, `/var/lib/semaphore`, `/tmp/semaphore`) is a mounted data folder. `HOME` points to
  `/var/lib/semaphore` so Ansible can keep its local files there.
- First start: the upstream `server-wrapper` runs `semaphore setup` once (only while `config.json` does not
  exist). That step writes `config/config.json` with random cookie and access-key encryption keys and
  creates the admin account. A small entrypoint addition creates the admin password before that step:
  18 random hex characters in `login/admin-password.txt` (mode 644, so the owner can open it in the File
  Manager), passed with the image's own `SEMAPHORE_ADMIN_PASSWORD_FILE` support. No password or key is
  hard-coded, and the password is generated only on a fresh install.
- Everything else Semaphore writes is created with umask 077 (`config.json` and `database.sqlite` are
  mode 600).
- Healthcheck: Semaphore's own `GET /api/ping` with curl.

## Results

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` (both architectures) | check passed |
| Container user | uid=1000 gid=1000 (no root, no privileged mode, no host network) |
| Start-up | healthy after about 35 s |
| Sign-in | user `admin` with the password from `login/admin-password.txt` (screenshot 01) |
| Project set-up | created the project "Home lab", a repository pointing at a folder of playbooks, the static inventory "This container" (`localhost ansible_connection=local`, screenshot 02), a variable group and the task template "Hello from the NAS" |
| Run | ran the template: Ansible 13.5.0 executed the playbook (`ping` and `debug` tasks), status Success, `ok=2 failed=0` (screenshots 03 and 04) |
| Password change | changed the admin password through `POST /api/users/{id}/password` (the call behind Admin > Edit Account), restarted the container: the new password works, the file does not reset it |
| Uninstall / reinstall (data kept) | healthy again after 35 s; sign-in works, project, template and task history kept, no new password generated |

Notes for users and reviewers

- The description (`important`) tells users where the first admin password is, how to change it, and that a
  changed password is kept.
- Tasks run inside the container; to manage other machines, users add an SSH key in the Key Store.
- Data: `DockerAppData/plainkit-semaphore/` with `config`, `data`, `work`, `login`.
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues
