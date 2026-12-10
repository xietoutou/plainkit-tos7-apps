# ZenNotes 2.98.0 for TOS 7: test report

Package: `plainkit-zennotes` (x86_64 and aarch64), images `adibhanna/zennotes:2.98.0` (official ZenNotes
server image, multi-arch, Docker Hub, built from https://github.com/ZenNotes/znserver) and `alpine:3.25.0`.

Why two services: the ZenNotes server refuses to start on a LAN address without an access token, and TOS 7
has no install-time input and forbids hardcoded secrets. The small `plainkit-zennotes-token` service
(alpine, non-root, read-only root filesystem, all capabilities dropped) writes a random 256-bit token to
`data/auth-token` (mode 600) on first start only, then stays idle; its healthcheck is "token file exists".
The server waits for it (`depends_on: service_healthy`) and reads the token through `ZENNOTES_AUTH_TOKEN_FILE`.
Every install therefore gets its own token, and nothing secret is in the package or in any log.

Environment: Ubuntu 22.04, Docker 24.0.7 / Compose v2, install simulated the way the App Center does it
(data directories owned by 1000:1000, then pull, create, start). The web UI was opened from another
machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` (both architectures) | check passed |
| Container users | both uid=1000 gid=1000; read-only root filesystem, `cap_drop: ALL`, `no-new-privileges` |
| Start-up | both services healthy after about 35 s (`/zennotes-server healthcheck`, token file check) |
| Token | 64 hex characters, file mode 600, owned by 1000:1000 |
| Sign-in | token pasted into the sign-in dialog, session cookie kept (screenshot 01) |
| Vault | `/workspace` connected automatically, welcome note shown (screenshot 02) |
| Basic function | created a note with text, tasks, a tag and a table; split view renders it, and the file `inbox/Garden plan.md` appears in `DockerAppData/plainkit-zennotes/vault` with the same Markdown (screenshot 03) |
| Uninstall / reinstall (data kept) | both services healthy again after 35 s; token unchanged, sign-in works, notes and tag still there |

Notes for users and reviewers

- The token file is `DockerAppData/plainkit-zennotes/data/auth-token`. To change the token, stop the app,
  delete that file and start the app again.
- Notes are plain Markdown files in `DockerAppData/plainkit-zennotes/vault` and can be backed up or edited
  with any tool.
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues
