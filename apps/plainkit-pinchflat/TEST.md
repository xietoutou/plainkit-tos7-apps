# Pinchflat 2025.6.6 for TOS 7: test report

Package: `plainkit-pinchflat` (x86_64 and aarch64), image `keglin/pinchflat:v2025.6.6`
(official, multi-arch, Docker Hub; the newest upstream release that is published for both architectures).

Environment: Ubuntu 22.04, Docker 24.0.7 / Compose v2, install simulated the way the App Center does it
(data directories owned by 1000:1000, then pull, create, start).

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` (both architectures) | check passed |
| Container user | uid=1000 gid=1000 (no root, no privileged mode, no host network) |
| Start-up | healthy after about 35 s (healthcheck `GET /healthcheck`) |
| First start | yt-dlp updates itself to the current release (2026.12.06) as the non-root user |
| Web UI | `http://<NAS-IP>:18945` opens Pinchflat (screenshot 01) |
| Basic function | created a media profile (480p) and a channel source in the web UI; the channel was indexed and its video was downloaded to `/downloads/<source>/` as MP4 within a minute (screenshots 01 to 04) |
| Uninstall / reinstall (data kept) | healthy again after 35 s; profile, source and downloaded video still listed |

Notes for users and reviewers

- Pinchflat has no login of its own. Keep it on the local network.
- Downloaded videos go to `DockerAppData/plainkit-pinchflat/downloads`, settings and the database to
  `DockerAppData/plainkit-pinchflat/config`. Media servers on the NAS can read the downloads folder.
- yt-dlp prints a warning that no JavaScript runtime is installed in the upstream image, so some YouTube
  formats may be unavailable. Downloads still work; this comes from the upstream image, not the package.
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues
