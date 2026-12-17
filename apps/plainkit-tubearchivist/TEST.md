# Tube Archivist 0.6.1 for TOS 7: test report

Package: `plainkit-tubearchivist` (x86_64 and aarch64). Images, all multi-arch on Docker Hub:
- `bbilly1/tubearchivist:v0.6.1` (the upstream project's official image, unmodified);
- `elasticsearch:9.5.7` (Docker official image);
- `redis:8.12.2` (Docker official image; Redis 8 includes the JSON module Tube Archivist needs);
- `alpine:3.25.0`.

Environment: Ubuntu 22.04, Docker 24.0.7 / Compose v2. The install was simulated the way the App Center does it:
the data directory is owned by 1000:1000, then the images are pulled, created and started. The site was opened
from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- Upstream's compose file uses a fixed admin password (`verysecret`) and a fixed Elasticsearch password. Here
  `plainkit-tubearchivist-secrets` (alpine, read-only root, all capabilities dropped) creates both on first start:
  `secrets/es_password` (mode 600, used by Elasticsearch and the app through `ELASTIC_PASSWORD_FILE`) and
  `login/admin-password.txt` (mode 644, `TA_PASSWORD_FILE`). Existing files are never overwritten.
- Upstream creates the `admin` user only when no user exists, so a password changed later is kept across
  restarts and reinstalls.
- All four containers run as `user: 1000:1000` (checked with `id` in each). The app's log prints a Celery
  "running the worker with superuser privileges" warning; the same log line shows `uid=1000 euid=1000`, so the
  warning is a false alarm.
- Elasticsearch runs single-node with security on and a 1 GB heap (`-Xms1g -Xmx1g`), as upstream recommends.
  `path.repo` points into the `es` folder so the app's index snapshots stay with the data.
- `TA_HOST=*`: the NAS address is not known in advance. The web page's own requests are same-origin, which
  Django's CSRF check accepts without a fixed address; logging in and all actions below worked from the LAN IP.
- Healthchecks: app `GET /api/health/`; Elasticsearch `_cluster/health` (yellow or better) with the generated
  password; Redis `redis-cli ping`; secrets: both files present.
- Memory measured after the download test: Elasticsearch about 1.6 GB, app about 0.8 GB, Redis 14 MB, so the
  description recommends a NAS with at least 4 GB of RAM.

## Results

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` (both architectures) | check passed |
| Container user | uid=1000 for the app, Elasticsearch, Redis and the secrets container; all data files owned by 1000 |
| Start-up | all four containers healthy in about 2 minutes (Elasticsearch needs most of it) |
| Sign-in | upstream's default password `verysecret` is refused (screenshot 01); `admin` with the generated password signs in |
| Add to queue | pasted `https://www.youtube.com/watch?v=jNQXAC9IVRw` under Downloads > Add to download queue; the video ("Me at the zoo", 19 s) was added with title, channel and thumbnail in about 30 seconds (screenshot 02) |
| Download | "Download now" downloaded the video with yt-dlp to `youtube/<channel id>/jNQXAC9IVRw.mp4`; it appears under Recent Videos (screenshot 03). YouTube did not block this download in the test network |
| Playback | the video page plays the file in the browser (playback position 3.8 s after 4 s; screenshot 04) |
| Uninstall + reinstall (data kept) | done twice: the same password still signs in, and the video, its metadata and the index are still there (screenshot 05) |

## Notes for users and reviewers

- The description (`important`) explains:
  - the `admin` sign-in and where the generated password is stored;
  - that Elasticsearch reserves 1 GB of memory (4 GB of RAM recommended) and that the first start takes about
    two minutes;
  - that downloads depend on YouTube, which may slow down or block some networks, and that users should only
    download videos they are allowed to keep;
  - that the page answers on any address of the NAS, so the port should not be exposed directly to the internet.
- Data: `DockerAppData/plainkit-tubearchivist` (`youtube`, `cache`, `es`, `redis`, `secrets`, `login`).
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues

## Package revision 0.6.1.1

Redis is started with `--ignore-warnings ARM64-COW-BUG`. On arm64 it tests the kernel for an old copy-on-write
bug at start and exits when the test fails, which stops the app (seen in the aarch64 review of another
PlainKit package). Test with the Redis image as uid 1000, read-only, under QEMU for arm64: without the option it
exits with code 1 at start, with it it runs and accepts connections. On amd64 the option changes nothing.
Nothing else in the package changed.
