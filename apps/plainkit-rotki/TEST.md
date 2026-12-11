# rotki 1.44.3 for TOS 7: test report

Package: `plainkit-rotki` (x86_64 and aarch64), images `rotki/rotki:v1.44.3` (the official rotki image,
multi-arch, Docker Hub) and `busybox:1.37.0-musl`.

Environment: Ubuntu 22.04, Docker 24.0.7 / Compose v2. The install was simulated the way the App Center does it:
the data directory is owned by 1000:1000, then the images are pulled, created and started. The site was opened from another machine
through the host's LAN IP over plain HTTP, the way users open it on a NAS.

## Packaging notes

- The rotki image runs its supervisor (`starling --mode docker`) as root by default and binds port 80.
  In this package it runs as `user: 1000:1000`:
  - `ROTKI_HTTP_PORT=8080` makes it listen on 8080;
  - `/data`, `/logs` and `/config` are volumes;
  - `/tmp` and `/run` (control socket) are tmpfs.
  The supervisor logs "starling is not root; skipping privilege separation", and the core, colibri and the HTTP
  proxy all run as uid 1000.
- rotki warns that a Docker instance without `ROTKI_SESSION_KEY` lets anyone who can reach it use the API.
  This package always sets a random key:
  - `plainkit-rotki-secrets` (busybox, read-only root, all capabilities dropped) creates
    `secrets/session_key` (64 hex characters, mode 600) on first start.
  - rotki reads this key only from the environment, and its image has no shell. So the secrets service also copies
    its static busybox binary to `launcher/`.
  - The rotki entrypoint uses it to read the key into `ROTKI_SESSION_KEY` and then executes the image's own command
    unchanged.
  - Result: the API returns 401 without a signed-in session cookie (tested).
- Healthcheck: the image's own `starling healthcheck`.

## Results

| Check | Result |
|---|---|
| TOSAppSelfTestingTool 1.0.3 `-c` (both architectures) | check passed |
| Container user | uid 1000 for every process (starling, rotki core, colibri, busybox) |
| Start-up | both services healthy in about 35 seconds |
| Session protection | log shows "session cookie auth enabled"; `GET /api/1/balances/manual` without a session returns 401 |
| Account wizard | created a local profile with password, premium "No", usage analytics switched off (screenshots 01–03) |
| Use | added three manual balances (BTC, ETH, EUR bank account) through the REST API with the browser session. They are listed with live prices, and the dashboard total is about 17,700 USD (screenshots 04, 05). The General settings show analytics off (screenshot 06) |
| Uninstall / reinstall (data kept) | both healthy again. Signing in from a fresh browser with the same profile and password works, and the three balances are still there (screenshot 07). The API still returns 401 without a session |

## Notes for users and reviewers

- The description (`important`) says the password encrypts the database and cannot be recovered. It also says that
  analytics can be switched off, that prices come from public services over the internet, and that Premium is
  optional and paid.
- Data: `DockerAppData/plainkit-rotki/` with `data`, `logs`, `config`, `secrets`, `launcher`.
- Support and feedback: https://github.com/xietoutou/plainkit-tos7-apps/issues
