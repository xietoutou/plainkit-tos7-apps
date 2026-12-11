# OliveTin 3000.24.1 for TOS 7: test report

Package: `plainkit-olivetin` (x86_64 and aarch64), image `jamesread/olivetin:3000.24.1` (the official OliveTin
image, multi-arch, Docker Hub).

Environment: Ubuntu 22.04, Docker 24.0.7 / Compose v2. The install was simulated the way the App Center does it:
the data directory is owned by 1000:1000, then the image is pulled, the container is created and started. The site was opened from another machine
through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- Single container, `user: 1000:1000`. The image's own user is already uid 1000, and the only volume is `/config`.
- The image ships a demo `config.yaml` inside `/config`, which the volume hides. On first start the entrypoint
  writes a NAS-oriented `config.yaml` (only if none exists) and then runs `/usr/bin/OliveTin` unchanged. This
  default config has six actions:
  - ping a host;
  - check a website;
  - DNS lookup;
  - call a webhook;
  - free space of the app folder;
  - date and uptime.
- All actions that take arguments use the `exec` form with typed arguments (`ascii_identifier`, `int`, `url`),
  so user input is never passed through a shell. OliveTin itself refuses `url` arguments in shell actions.
- Port 1337 in the container is published as 11337. The healthcheck is `curl /`.

## Results

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` (both architectures) | check passed |
| Container user | uid=1000 |
| Start-up | healthy in about 35 seconds |
| Actions page | the six packaged actions are shown (screenshot 01) |
| Action with arguments | "Ping a host" asks for host and count (screenshot 02); `1.1.1.1` × 2 gives "2 packets transmitted, 2 received" (screenshot 03) |
| URL argument | "Check a website" with `https://example.com` gives "HTTP 200" (screenshot 04) |
| Other actions | DNS lookup returns the addresses; free space shows the `/config` volume |
| Logs | every run is listed with status Completed (screenshot 05) |
| Edit config + reinstall (data kept) | added an action to `config/config.yaml` with a text editor. After uninstall and reinstall, the packaged actions and the new action are shown, and the new action runs (screenshots 06, 07). An existing config is never overwritten |

## Notes for users and reviewers

- The description (`important`) states three things:
  - there is no sign-in by default (keep it on the home network or add local users);
  - actions run inside the container, not on the NAS system;
  - how to edit `config.yaml`.
- The execution log is kept in memory by OliveTin, so it starts empty after a restart.
- Data: `DockerAppData/plainkit-olivetin/config`.
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues
