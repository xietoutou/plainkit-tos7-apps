# OmniTools 0.7.0 for TOS 7: test report

Package: `plainkit-omnitools` (x86_64 and aarch64), image `iib0011/omni-tools:0.7.0` (official OmniTools
image, multi-arch amd64/arm64, Docker Hub, built 2026-10-20 together with the v0.7.0 release; the header of
the page shows the upstream build label "v0.6.0 (3962355)").

Environment: Ubuntu 22.04, Docker 24.0.7 / Compose v2, install simulated the way the App Center does it.
The web UI was opened from another machine through the host's LAN IP over plain HTTP, the way users open it
on a NAS.

## Packaging notes

- OmniTools is a static web app: the image is `nginx:alpine` serving the built files. All 134 tools run in
  the browser; the container stores nothing, so the package mounts no volumes.
- Hardening: `user: 1000:1000`, `read_only: true`, `cap_drop: ALL`, `no-new-privileges`, `/tmp` as tmpfs.
  Because a non-root nginx cannot bind port 80 or write to `/var/cache/nginx`, the entrypoint writes a small
  nginx config to `/tmp` (listen 8080, temp paths and pid in `/tmp`, same `try_files` single-page fallback
  as the upstream image) and starts nginx with it.
- Plain HTTP compatibility: browsers only offer `crypto.randomUUID()` and `navigator.clipboard` on HTTPS
  or localhost. Opened as `http://<NAS IP>:18083` the upstream video/audio tools fail with
  "crypto.randomUUID is not a function" and the text "Copy to clipboard" buttons do nothing. nginx's
  `sub_filter` adds a short script to the HTML head that provides `crypto.randomUUID` (from
  `crypto.getRandomValues`) and a text-only `navigator.clipboard.writeText` (via `document.execCommand`)
  when the browser does not offer them. On HTTPS the browser's own functions are used and the script does
  nothing. The image and its files are unchanged.
- Healthcheck: `wget --spider http://127.0.0.1:8080/`.

## Results

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` (both architectures) | check passed |
| Container user | uid=1000 gid=1000, read-only root file system, all capabilities dropped |
| Start-up | healthy after the first healthcheck; nginx starts immediately |
| Home page | 14 categories, 134 tools (screenshot 01) |
| JSON prettify | minified JSON in, indented JSON out; "Copy to clipboard" copies the result and shows "Text copied" (screenshot 02) |
| Image resize | PNG 1440x900 in, downloaded PNG 800x500 (screenshot 03) |
| PDF merge | two one-page PDFs in, downloaded `merged.pdf` with 2 pages in the right order (checked with pypdf) (screenshot 04) |
| Video flip | 2 s H.264 MP4 in, flipped MP4 downloaded after about 5 s, 320x240, 2 s (checked with ffmpeg) (screenshot 05); without the compatibility script this tool fails over plain HTTP |
| Network | requests from the browser to the internet: icons (api.iconify.design), the GitHub star button, and for some tools the code editor (cdn.jsdelivr.net) and the ffmpeg.wasm core (unpkg.com). No file content is sent anywhere. |
| Uninstall / reinstall | nothing to keep; healthy again after reinstall |

Notes for users and reviewers

- The description (`important`) says files are processed in the browser, nothing is stored on the NAS,
  which parts need internet access in the browser, and what the compatibility script changes.
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues
