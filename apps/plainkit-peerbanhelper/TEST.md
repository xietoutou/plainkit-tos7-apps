# PeerBanHelper 9.7.0 for TOS 7: test report

Package: `plainkit-peerbanhelper` (x86_64 and aarch64). Image, used unmodified and pulled from Docker Hub for amd64
and arm64:

- `ghostchu/peerbanhelper:v9.7.0`: the official PeerBanHelper image (GPL-3.0), built by the project from
  https://github.com/PBH-BTN/PeerBanHelper. It contains the Java server with the web interface, on BellSoft
  OpenJDK 25, with SQLite as database.

Environment: Ubuntu 22.04, Docker 29.1 / Compose v2. The install was simulated the way the App Center does it: the
data directories are owned by 1000:1000, then the image is pulled, created and started. The web interface was used
from another machine through the host's LAN IP over plain HTTP, the way users open it on a NAS. For the downloader
test and the screenshots a qBittorrent 5.3.1 container (linuxserver/qbittorrent, test only, not part of the package)
was added on the same network, without any torrent.

## Packaging notes

- One container, `plainkit-peerbanhelper`. Port 18190 to 9898 (web interface and API).
- It runs as `1000:1000` with all capabilities dropped, `no-new-privileges` and a read-only root file system
  (`/tmp` as tmpfs with exec, SQLite unpacks and loads its native library there). The image runs as root by default,
  nothing in the app needs it. `data/` is the only written path of the app. `TZ=UTC`.
- Java heap: the image starts Java with `-XX:MaxRAMPercentage=85.0`, which on a NAS with much RAM allows a heap of
  many GB. The command is the upstream one with `-Xmx768m` in its place (and without the macOS and Windows
  `--add-opens` flags).
- Sign-in: upstream starts with an empty token in `config.yml`, and the first visitor of the web interface sets the
  token in a setup wizard (OOBE). On a NAS anyone on the network could do that first. The start command:
  - writes `login/webui-token.txt` with a random token (`pbh-` and 30 hex digits) when the file is missing;
  - checks the file (a Token line of at least 12 characters of letters, digits, dot, dash and underscore, otherwise
    the container stops with a message);
  - creates `data/config/config.yml` from the defaults inside the jar when it is missing, with
    `privacy.analytics: false` (upstream asks about the anonymous statistics in the wizard that is skipped here);
  - at every start, compares the `server.token` in `config.yml` with the file and writes the file's token when they
    differ. The file is the source of the token, also over a token changed under Settings.
  With a token set, PeerBanHelper does not load the setup wizard at all (its routes answer "Given route not
  available").
- Health check: `GET /api/metadata/manifest` and a look for `installationId` in the answer. While PeerBanHelper
  starts, port 9898 answers every path with a "starting" page (HTTP 200), so a plain status check would report the
  app healthy too early.
- Upstream behaviour kept as is: the "starting" page shows the start log to anyone who opens the address during the
  few seconds of the start (the log does not contain the token). The BTN cloud network is off by default upstream and
  stays off. Rule subscriptions, the IP database updates and the internet access check run as upstream intends, see
  the privacy note in app.json.

## Results (x86_64)

- Fresh install: healthy after 10 s (pull excluded), PeerBanHelper reports "started in 3856ms". The log shows the
  PlainKit lines about the new token file, the new `config.yml` with the statistics off and the applied token. The
  package's compose file and the tested one are identical (paths aside). Only 9898 listens (plus Docker's DNS on
  127.0.0.11).
- At first start PeerBanHelper downloads GeoLite2-City, GeoLite2-ASN and GeoCN (about 68 MB in `data/ipdb`) and the
  default rule subscription (1088 rules).
- Without sign-in: the API answers "you are not logged in". A wrong token is refused (Bearer header and
  `/api/auth/login`), the file token works for both. The setup wizard route `/api/oobe/init` is not available.
  `/api/metadata/manifest` is public upstream and shows `analytics:false`.
- In the browser at the LAN address: sign-in page, status page, rule subscriptions, preferences. A qBittorrent 5.3.1
  test container was added under Connected Downloaders (address by container name, user and password) and shows the
  status Normal.
- Restart: stop about 1 s (Java ends with 143 after its shutdown hooks, the log ends with "All done"), healthy again
  after about 8 s, no PlainKit line, the token and the data are kept.
- Own token written into the file: applied at the next start, the new token works, the old one is refused.
- Token changed in `config.yml` (the way Settings saves it) while the file stays the same: at the next start the
  token from the file is written back and works, the other one is refused. Restarts after that do not log anything.
- Invalid file (a 5-character token, a token with spaces): the container stops with "PlainKit:
  login/webui-token.txt needs a Token line (at least 12 characters: letters, digits, dot, dash, underscore)" and
  starts again once the file is fixed.
- Token reset: after deleting the file and restarting, a new token is written and works, the previous one is
  refused.
- Container recreated (down and up): token, installation id and settings kept, the anonymous statistics still off.
- Logs: no token (container log and `data/logs`).
- `/tmp`: SQLite unpacks its native library there and loads it, so the tmpfs keeps exec.
- Outbound connections seen after a restart: www.google.com and www.qq.com (internet access check of PeerBanHelper)
  and Cloudflare addresses of pbh-btn.com (rule subscription). Nothing else, the statistics stay off.
- Memory: about 350 to 500 MB.

## Results (aarch64, QEMU)

- Image `ghostchu/peerbanhelper:v9.7.0` (linux/arm64), run under QEMU user emulation on x86_64.
- Fresh install: healthy after 145 s under emulation (PeerBanHelper reports "started in 155905ms"), with the same
  PlainKit lines as on x86_64.
- Without sign-in the API answers "you are not logged in", a wrong token is refused, the file token works with the
  Bearer header and on `/api/auth/login`, the setup wizard route is not available, the statistics are off.
- Restart: healthy again after about 150 s under emulation, no PlainKit line, the token still works.
- `uname -m` in the container: aarch64.
- Memory: about 1.2 GB under emulation during the first start (GeoIP download running).

## Screenshots

1. `01-sign-in.png`: sign-in page.
2. `02-status.png`: status page with a qBittorrent downloader connected.
3. `03-rule-subscriptions.png`: the default rule subscription (block list) with its rule count.
4. `04-ban-rules.png`: the ban rule settings (check interval, ban duration and the rule modules).
