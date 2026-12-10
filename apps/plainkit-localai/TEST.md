# LocalAI 5.2.0 for TOS 7: test report

Package: `plainkit-localai` (x86_64 and aarch64), image `localai/localai:v5.2.0` (official, multi-arch, Docker Hub).

Environment: Ubuntu 22.04, Docker 24.0.7 / Compose v2, install simulated the way the App Center does it
(data directories owned by 1000:1000, then pull, create, start).

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` (both architectures) | check passed |
| Container user | uid=1000 gid=1000 (no root, no privileged mode, no host network) |
| Start-up | healthy after about 35 s (healthcheck `GET /readyz`) |
| First start | downloads the CPU llama.cpp backend into `/backends` (about 30 s) |
| Web UI | `http://<NAS-IP>:18080` opens the LocalAI app (screenshot 01) |
| Model gallery | browse and install models from the built-in gallery (screenshot 02) |
| Basic function, API | installed `gemma-3-270m-it-qat`, `POST /v1/chat/completions` answered in 5.8 s |
| Basic function, web chat | installed `qwen3-0.6b`, asked a question in the web chat, full answer (screenshot 03) |
| Uninstall / reinstall (data kept) | healthy again after 35 s, installed models still listed |

Notes for users and reviewers

- CPU only. Small models (1 to 4B parameters) work best; the web chat uses tool calling, so pick a model
  that supports it (for example Qwen3). Some tiny models such as Gemma 3 270M answer through the API but
  their chat template does not accept the web chat's tool prompts.
- All data stays under `DockerAppData/plainkit-localai/` (models, backends, data, configuration).
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues
