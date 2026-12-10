# PicoClaw 0.3.1 for TOS 7: test report

Package: `plainkit-picoclaw` (x86_64 and aarch64), image `sipeed/picoclaw:v0.3.1-launcher`
(official Sipeed image with the web launcher, multi-arch, Docker Hub).

Environment: Ubuntu 22.04, Docker 24.0.7 / Compose v2, install simulated the way the App Center does it
(data directory owned by 1000:1000, then pull, create, start). The web UI was opened from another machine
through the host's LAN IP over plain HTTP, the way users open it on a NAS. As the model backend, LocalAI
(our package `plainkit-localai`, model `qwen3-0.6b`, CPU only) ran on the same host, the way a NAS user
would combine the two apps.

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` (both architectures) | check passed |
| Container user | uid=1000 gid=1000 (no root, no privileged mode, no host network) |
| Start-up | healthy after about 35 s (healthcheck `GET /`) |
| First run | `/launcher-setup` asks for a dashboard password (screenshot 01); after that the dashboard requires sign-in |
| Add model | Models > Add Model: provider OpenAI-compatible, base URL `http://<NAS-IP>:18080/v1`, model `qwen3-0.6b`; "Test Connection" successful, 5 ms (screenshot 02) |
| Chat | selected the model, started the gateway, asked a question in the web chat; reasoning and answer shown after about 40 s on CPU (screenshot 03) |
| Uninstall / reinstall (data kept) | healthy again after 35 s; sign-in page (password kept), model still configured, chat history kept |

Notes for users and reviewers

- PicoClaw needs an AI model: a cloud provider API key or a local OpenAI-compatible server (LocalAI, Ollama).
- Upstream marks PicoClaw as early development (before 1.0); the description tells users to keep it on the
  local network.
- Data: `DockerAppData/plainkit-picoclaw/data` (config, dashboard password database, workspace, memory, logs).
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues
