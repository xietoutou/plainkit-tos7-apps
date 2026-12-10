# Sportarr 4.1.13.1123 for TOS 7: test report

Package: `plainkit-sportarr` (x86_64 and aarch64), image `sportarr/sportarr:4.1.13.1123`
(official Sportarr image, multi-arch, Docker Hub).

Environment: Ubuntu 22.04, Docker 24.0.7 / Compose v2, install simulated the way the App Center does it
(data directory owned by 1000:1000, then pull, create, start). The web UI was opened from another machine
through the host's LAN IP over plain HTTP, the way users open it on a NAS.

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` (both architectures) | check passed |
| Container user | uid=1000 gid=1000 (no root, no privileged mode, no host network) |
| Start-up | healthy after about 35 s (healthcheck `GET /ping`) |
| First run | the setup guide opens; in its "Secure your instance" step we chose "Forms (login page)" and set a username and password (screenshot 01). From then on the UI shows a sign-in page to anyone who is not logged in |
| Root folder | Settings > Media Management > Add Root Folder `/sports` accepted (screenshot 02); `/sports` is the package's `sports` folder, created at install time |
| Add league | Add League: searched "English Premier League", chose two teams (screenshot 03); the league synced from the Sportarr metadata service: 2220 events, 47 upcoming events monitored (screenshots 04, 05) |
| Uninstall / reinstall (data kept) | healthy again after 40 s; sign-in page still required, league, root folder and events kept |

Not tested: downloading events. That needs the user's own download client (qBittorrent, Transmission,
SABnzbd, ...) and indexer accounts; the health page lists both as missing until they are added.

Notes for users and reviewers

- Without a login set in the setup guide (or in Settings > General > Security), anyone on the network can open
  Sportarr; the description tells users to set one.
- By default Sportarr sends anonymous usage data to sportarr.net (upstream default); the description says
  where to turn it off (Settings > General).
- Data: `DockerAppData/plainkit-sportarr/config` (database, settings, logs), `downloads` (for the download
  client's finished files), `sports` (the organised library).
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues
